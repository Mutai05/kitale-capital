from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db.models import F
from django.urls import reverse
from django.utils import timezone

from apps.marketing.models import (
    NewsletterBroadcast,
    NewsletterBroadcastRecipient,
    NewsletterSubscriber,
)
from apps.notifications.models import NotificationLog
from apps.notifications.services import send_email_notification


class Command(BaseCommand):
    help = "Deliver queued newsletter broadcasts in bounded, resumable batches."

    def add_arguments(self, parser):
        parser.add_argument("--batch-size", type=int, default=50)
        parser.add_argument("--max-attempts", type=int, default=3)
        parser.add_argument("--broadcast-id", type=int)
        parser.add_argument(
            "--retry-failed",
            action="store_true",
            help="Retry previously failed recipients, up to --max-attempts.",
        )

    def handle(self, *args, **options):
        batch_size = options["batch_size"]
        max_attempts = options["max_attempts"]
        if batch_size < 1:
            raise CommandError("--batch-size must be greater than zero.")
        if max_attempts < 1:
            raise CommandError("--max-attempts must be greater than zero.")

        eligible_statuses = [
            NewsletterBroadcast.Status.QUEUED,
            NewsletterBroadcast.Status.PROCESSING,
        ]
        if options["retry_failed"]:
            eligible_statuses.extend([
                NewsletterBroadcast.Status.PARTIAL,
                NewsletterBroadcast.Status.FAILED,
            ])
        broadcasts = NewsletterBroadcast.objects.filter(status__in=eligible_statuses)
        if options["broadcast_id"]:
            broadcasts = broadcasts.filter(pk=options["broadcast_id"])

        for broadcast in broadcasts.order_by("created_at"):
            self._process_broadcast(
                broadcast,
                batch_size=batch_size,
                max_attempts=max_attempts,
                retry_failed=options["retry_failed"],
            )

    def _process_broadcast(self, broadcast, *, batch_size, max_attempts, retry_failed):
        stale_before = timezone.now() - timedelta(minutes=10)
        NewsletterBroadcastRecipient.objects.filter(
            broadcast=broadcast,
            status=NewsletterBroadcastRecipient.Status.PROCESSING,
            updated_at__lt=stale_before,
        ).update(
            status=NewsletterBroadcastRecipient.Status.FAILED,
            last_error="Delivery was interrupted before the outcome was recorded; inspect notification logs before retrying.",
        )

        retry_statuses = [NewsletterBroadcastRecipient.Status.PENDING]
        if retry_failed:
            retry_statuses.append(NewsletterBroadcastRecipient.Status.FAILED)
        recipient_ids = list(
            NewsletterBroadcastRecipient.objects.filter(
                broadcast=broadcast,
                status__in=retry_statuses,
                attempt_count__lt=max_attempts,
            ).order_by("pk").values_list("pk", flat=True)[:batch_size]
        )

        broadcast.status = NewsletterBroadcast.Status.PROCESSING
        broadcast.save(update_fields=["status"])

        for recipient_id in recipient_ids:
            claimed = NewsletterBroadcastRecipient.objects.filter(
                pk=recipient_id,
                status__in=retry_statuses,
                attempt_count__lt=max_attempts,
            ).update(
                status=NewsletterBroadcastRecipient.Status.PROCESSING,
                attempt_count=F("attempt_count") + 1,
                last_error="",
                updated_at=timezone.now(),
            )
            if not claimed:
                continue

            recipient = NewsletterBroadcastRecipient.objects.select_related("broadcast").get(
                pk=recipient_id
            )
            subscriber = NewsletterSubscriber.objects.filter(
                email=recipient.email,
                unsubscribe_token=recipient.unsubscribe_token,
                is_active=True,
            ).first()
            if subscriber is None:
                recipient.status = NewsletterBroadcastRecipient.Status.SKIPPED
                recipient.last_error = "Subscriber is no longer active."
                recipient.save(update_fields=["status", "last_error", "updated_at"])
                continue

            unsubscribe_url = (
                f"{settings.SITE_URL.rstrip('/')}"
                f"{reverse('core:newsletter_unsubscribe', kwargs={'token': subscriber.unsubscribe_token})}"
            )
            notification = send_email_notification(
                "newsletter_broadcast",
                recipient.email,
                {
                    "name": recipient.name or recipient.email,
                    "subject": broadcast.subject,
                    "body": broadcast.body,
                    "unsubscribe_url": unsubscribe_url,
                },
            )
            if notification and notification.status == NotificationLog.Status.SENT:
                recipient.status = NewsletterBroadcastRecipient.Status.SENT
                recipient.sent_at = timezone.now()
                recipient.last_error = ""
                recipient.save(update_fields=["status", "sent_at", "last_error", "updated_at"])
            else:
                recipient.status = NewsletterBroadcastRecipient.Status.FAILED
                recipient.last_error = (
                    notification.error if notification else "No notification result was returned."
                )
                recipient.save(update_fields=["status", "last_error", "updated_at"])

        recipients = broadcast.recipients
        remaining_statuses = [
            NewsletterBroadcastRecipient.Status.PENDING,
            NewsletterBroadcastRecipient.Status.PROCESSING,
        ]
        if retry_failed:
            remaining_statuses.append(NewsletterBroadcastRecipient.Status.FAILED)
        pending_count = recipients.filter(
            status__in=remaining_statuses,
            attempt_count__lt=max_attempts,
        ).count()
        sent_count = recipients.filter(status=NewsletterBroadcastRecipient.Status.SENT).count()
        failed_count = recipients.filter(status=NewsletterBroadcastRecipient.Status.FAILED).count()
        skipped_count = recipients.filter(status=NewsletterBroadcastRecipient.Status.SKIPPED).count()
        broadcast.sent_count = sent_count
        broadcast.failed_count = failed_count
        broadcast.skipped_count = skipped_count
        if pending_count:
            broadcast.status = NewsletterBroadcast.Status.PROCESSING
        else:
            broadcast.completed_at = timezone.now()
            if failed_count and sent_count:
                broadcast.status = NewsletterBroadcast.Status.PARTIAL
            elif failed_count:
                broadcast.status = NewsletterBroadcast.Status.FAILED
            else:
                broadcast.status = NewsletterBroadcast.Status.COMPLETED
        broadcast.save(update_fields=[
            "status", "sent_count", "failed_count", "skipped_count", "completed_at",
        ])
        self.stdout.write(
            f"{broadcast.pk}: sent {sent_count}, failed {failed_count}, skipped {skipped_count}"
        )

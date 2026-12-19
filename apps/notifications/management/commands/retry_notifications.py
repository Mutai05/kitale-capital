from django.core.mail import send_mail
from django.core.management.base import BaseCommand
from django.conf import settings
from django.utils import timezone

from apps.notifications.models import NotificationLog
from apps.notifications.sms import send_sms


class Command(BaseCommand):
    help = "Retry failed notifications that are due and below the attempt limit."

    def handle(self, *args, **options):
        due_logs = NotificationLog.objects.filter(
            status=NotificationLog.Status.FAILED,
            attempt_count__lt=3,
            next_attempt_at__isnull=False,
            next_attempt_at__lte=timezone.now(),
        ).order_by("next_attempt_at")[:100]

        retried = 0
        for log in due_logs:
            log.attempt_count += 1
            try:
                if log.channel == "email":
                    send_mail(
                        subject=log.subject,
                        message=log.body,
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[log.recipient],
                        fail_silently=False,
                    )
                else:
                    send_sms(log.recipient, log.body, log=False)
                log.status = NotificationLog.Status.SENT
                log.error = ""
                log.next_attempt_at = None
            except Exception as exc:
                log.status = NotificationLog.Status.FAILED
                log.error = str(exc)
                from datetime import timedelta
                log.next_attempt_at = timezone.now() + timedelta(minutes=5 * log.attempt_count)
            log.save(update_fields=[
                "attempt_count",
                "status",
                "error",
                "next_attempt_at",
                "updated_at",
            ])
            retried += 1

        self.stdout.write(self.style.SUCCESS(f"Retried {retried} notifications"))

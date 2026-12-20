"""
notifications/services.py

Central notification dispatch. Emails go through Django's email backend
(console in development, SMTP in production). SMS is a future integration —
it is logged and marked failed-safe rather than crashing the request path.
"""

import logging
from datetime import timedelta

from django.conf import settings
from django.core.mail import send_mail
from django.template import Context, Template
from django.utils import timezone

from .models import NotificationTemplate, NotificationLog

logger = logging.getLogger(__name__)


def render_template(body: str, context: dict) -> str:
    """Render a notification body with Django template placeholders."""
    return Template(body).render(Context(context))


def send_email_notification(code: str, recipient: str, context: dict) -> NotificationLog:
    """
    Send a templated email by template code.
    Creates a NotificationLog entry regardless of outcome so the
    communications history is always auditable.
    """
    template = NotificationTemplate.objects.filter(
        code=code,
        channel=NotificationTemplate.Channel.EMAIL,
        is_active=True,
    ).first()
    if template is None:
        log = NotificationLog.objects.create(
            channel=NotificationTemplate.Channel.EMAIL,
            recipient=recipient,
            subject=code,
            status=NotificationLog.Status.FAILED,
            error=f"No active email notification template is configured for '{code}'.",
        )
        logger.error("Email notification %s was not sent because its template is missing.", code)
        return log

    subject = render_template(template.subject, context)
    body = render_template(template.body, context)

    log = NotificationLog(
        template=template,
        channel=NotificationTemplate.Channel.EMAIL,
        recipient=recipient,
        subject=subject,
        body=body,
        attempt_count=1,
    )

    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            fail_silently=False,
        )
        log.status = NotificationLog.Status.SENT
    except Exception as exc:
        log.status = NotificationLog.Status.FAILED
        log.error = str(exc)
        log.next_attempt_at = timezone.now() + timedelta(minutes=5 * max(1, log.attempt_count))
        logger.warning("Email notification %s to %s failed: %s", code, recipient, exc)

    log.save()
    return log


def send_application_acknowledgement(application) -> NotificationLog | None:
    """
    Send the customer acknowledgement email after a successful application
    submission. Only sends when the applicant supplied an email address.
    """
    if not application.email:
        return None

    context = {
        "first_name": application.first_name,
        "reference": application.reference,
        "product": application.product.name if application.product else "financing enquiry",
        "site_name": settings.SITE_NAME,
        "site_url": settings.SITE_URL,
    }
    return send_email_notification("application_acknowledgement", application.email, context)

"""
notifications/sms.py — SMS gateway integration stub.

This module provides the interface that production SMS will plug into.
In Phase 9, replace `_send_via_gateway` with a call to your chosen
Kenyan SMS gateway (e.g. Africa's Talking, Infobip, or Twilio).

Usage anywhere in the platform:
    from apps.notifications.sms import send_sms
    send_sms("+254712345678", "Your reference is KC-APP-2026-000001.")
"""

import logging
from django.conf import settings

from .models import NotificationLog

logger = logging.getLogger(__name__)


def send_sms(recipient: str, message: str, log: bool = True) -> NotificationLog | None:
    """
    Send an SMS to a recipient phone number.

    - In development (DEBUG=True), logs the message to the console and
      creates a NotificationLog marked 'sent' so the log viewer works.
    - In production, calls _send_via_gateway. If that call fails, the
      log entry is marked 'failed' and no exception propagates.

    Returns the NotificationLog entry, or None if logging is disabled.
    """
    record = None
    if log:
        record = NotificationLog(
            channel="sms",
            recipient=recipient,
            subject="SMS",
            body=message[:500],
        )

    try:
        if settings.DEBUG:
            # Development: print to console only
            logger.info("[SMS → %s] %s", recipient, message)
            if record:
                record.status = NotificationLog.Status.SENT
        else:
            _send_via_gateway(recipient, message)
            if record:
                record.status = NotificationLog.Status.SENT
    except Exception as exc:  # noqa: BLE001
        logger.warning("SMS to %s failed: %s", recipient, exc)
        if record:
            record.status = NotificationLog.Status.FAILED
            record.error = str(exc)

    if record:
        record.save()
    return record


def _send_via_gateway(recipient: str, message: str) -> None:
    """
    Production SMS dispatch.

    Replace the NotImplementedError with real gateway calls in Phase 9.

    Example for Africa's Talking:
        import africastalking
        africastalking.initialize(settings.AT_USERNAME, settings.AT_API_KEY)
        sms = africastalking.SMS()
        response = sms.send(message, [recipient], settings.SMS_SENDER_ID)

    Example for Twilio:
        from twilio.rest import Client
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        client.messages.create(body=message, from_=settings.TWILIO_NUMBER, to=recipient)
    """
    raise NotImplementedError(
        "SMS gateway not configured. Set up _send_via_gateway() in "
        "apps/notifications/sms.py and add gateway credentials to .env.production"
    )


def send_application_sms(application) -> NotificationLog | None:
    """Send the application acknowledgement SMS to the applicant."""
    if not application.phone:
        return None
    message = (
        f"Kitale Capital: Application received. Reference {application.reference}. "
        "Our team will contact you shortly."
    )
    return send_sms(application.phone, message)


def send_ticket_sms(ticket) -> NotificationLog | None:
    """Send a ticket acknowledgement SMS."""
    if not ticket.phone:
        return None
    message = f"Kitale Capital: Support request {ticket.reference} received. We will respond shortly."
    return send_sms(ticket.phone, message)

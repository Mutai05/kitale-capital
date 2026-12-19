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
import json
from datetime import timedelta
from django.utils import timezone
from urllib import request as urllib_request
from urllib import error as urllib_error
from urllib.parse import urlencode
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
            attempt_count=1,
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
            record.next_attempt_at = timezone.now() + timedelta(minutes=5 * max(1, record.attempt_count))

    if record:
        record.save()
    return record


def _send_via_gateway(recipient: str, message: str) -> None:
    """
    Production SMS dispatch.

    Supports Africa's Talking environment variables:
      AT_USERNAME, AT_API_KEY, SMS_SENDER_ID
    """
    username = getattr(settings, "AT_USERNAME", "")
    api_key = getattr(settings, "AT_API_KEY", "")
    sender_id = getattr(settings, "SMS_SENDER_ID", "") or ""
    if not username or not api_key:
        raise RuntimeError("SMS gateway credentials are not configured.")

    payload = {
        "username": username,
        "to": recipient,
        "message": message,
    }
    if sender_id:
        payload["from"] = sender_id

    url = "https://api.africastalking.com/version1/messaging"
    data = urlencode(payload).encode("utf-8")
    req = urllib_request.Request(
        url,
        data=data,
        method="POST",
        headers={
            "Accept": "application/json",
            "apiKey": api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        },
    )
    try:
        with urllib_request.urlopen(req, timeout=10) as response:
            body = response.read().decode("utf-8")
            parsed = json.loads(body) if body else {}
            if response.status < 200 or response.status >= 300:
                raise RuntimeError(f"SMS gateway returned HTTP {response.status}")
            recipients = parsed.get("SMSMessageData", {}).get("Recipients", [])
            if recipients and recipients[0].get("status") not in ("Success", "Sent"):
                raise RuntimeError(recipients[0].get("status") or "SMS gateway rejected the recipient")
    except urllib_error.HTTPError as exc:
        raise RuntimeError(f"SMS gateway returned HTTP {exc.code}") from exc
    except urllib_error.URLError as exc:
        raise RuntimeError("SMS gateway is unreachable") from exc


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

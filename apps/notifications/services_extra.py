"""
notifications/services_extra.py — auxiliary notifications.

Customer acknowledgements for contact enquiries and support tickets plus
internal staff alerts for new records, all routed through the logged,
failure-safe dispatch service.
"""

from django.conf import settings

from .services import send_email_notification


def _internal_recipients():
    raw = getattr(settings, "INTERNAL_NOTIFICATION_EMAILS", "") or ""
    recipients = [r.strip() for r in raw.split(",") if r.strip()]
    if not recipients and settings.DEFAULT_FROM_EMAIL:
        recipients = [getattr(settings, "INTERNAL_NOTIFICATION_EMAIL", settings.DEFAULT_FROM_EMAIL)]
    return recipients


def send_contact_acknowledgement(enquiry):
    if not enquiry.email:
        return None
    return send_email_notification(
        "contact_acknowledgement",
        enquiry.email,
        {"name": enquiry.full_name, "reference": enquiry.reference},
    )


def send_ticket_acknowledgement(ticket):
    if not ticket.email:
        return None
    return send_email_notification(
        "ticket_acknowledgement",
        ticket.email,
        {"reference": ticket.reference},
    )


def notify_staff_new_application(application):
    context = {
        "reference": application.reference,
        "name": application.get_full_name(),
        "phone": application.phone,
        "product": application.product.name if application.product else "Unspecified",
        "amount": str(application.requested_amount),
    }
    logs = []
    for recipient in _internal_recipients():
        logs.append(send_email_notification("internal_new_application", recipient, context))
    return logs


def notify_staff_new_ticket(ticket):
    context = {"reference": ticket.reference, "subject": ticket.subject, "name": ticket.name}
    logs = []
    for recipient in _internal_recipients():
        logs.append(send_email_notification("internal_new_ticket", recipient, context))
    return logs


def notify_staff_new_enquiry(enquiry):
    context = {"reference": enquiry.reference, "subject": enquiry.subject, "name": enquiry.full_name}
    logs = []
    for recipient in _internal_recipients():
        logs.append(send_email_notification("internal_new_enquiry", recipient, context))
    return logs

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
    if not recipients:
        legacy_recipient = getattr(settings, "INTERNAL_NOTIFICATION_EMAIL", "")
        if legacy_recipient:
            recipients = [legacy_recipient]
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
        {
            "name": ticket.name,
            "reference": ticket.reference,
            "subject": ticket.subject,
        },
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


def send_application_status_update(application, previous_status):
    status_labels = dict(application.Status.choices)
    status = application.get_status_display()
    context = {
        "first_name": application.first_name,
        "reference": application.reference,
        "previous_status": status_labels.get(previous_status, previous_status),
        "status": status,
        "portal_url": f"{settings.SITE_URL.rstrip('/')}/portal/",
    }
    if application.email:
        send_email_notification("application_status_update", application.email, context)

    from .sms import send_sms

    message = (
        f"Kitale Capital: Application {application.reference} status updated to {status}."
    )
    if application.status == application.Status.DOCUMENTS_REQUESTED:
        message += f" Sign in or register at {context['portal_url']} to upload documents."
    return send_sms(application.phone, message)


def notify_application_assigned(application):
    officer = application.assigned_officer
    if not officer or not officer.email:
        return None

    return send_email_notification(
        "application_assigned_officer",
        officer.email,
        {
            "reference": application.reference,
            "name": application.get_full_name(),
            "phone": application.phone,
            "product": application.product.name if application.product else "Unspecified",
            "application_url": (
                f"{settings.SITE_URL.rstrip('/')}/administration/applications/{application.pk}/"
            ),
        },
    )


def notify_staff_new_ticket(ticket):
    context = {"reference": ticket.reference, "subject": ticket.subject, "name": ticket.name}
    logs = []
    for recipient in _internal_recipients():
        logs.append(send_email_notification("internal_new_ticket", recipient, context))
    return logs


def notify_ticket_assigned(ticket):
    officer = ticket.assigned_officer
    if not officer or not officer.email:
        return None

    return send_email_notification(
        "ticket_assigned_officer",
        officer.email,
        {"reference": ticket.reference, "subject": ticket.subject},
    )


def notify_task_assigned(task):
    officer = task.assigned_to
    if not officer or not officer.email:
        return None

    return send_email_notification(
        "task_assigned",
        officer.email,
        {
            "reference": task.reference,
            "title": task.title,
            "due_at": task.due_at.strftime("%d %b %Y %H:%M") if task.due_at else "Not scheduled",
            "task_url": (
                f"{settings.SITE_URL.rstrip('/')}/administration/tasks/{task.pk}/"
            ),
        },
    )


def notify_complaint_assigned(complaint):
    officer = complaint.investigating_officer
    if not officer or not officer.email:
        return None

    return send_email_notification(
        "complaint_assigned",
        officer.email,
        {
            "reference": complaint.ticket.reference,
            "subject": complaint.ticket.subject,
            "complaint_url": (
                f"{settings.SITE_URL.rstrip('/')}/administration/complaints/{complaint.pk}/"
            ),
        },
    )


def notify_staff_new_enquiry(enquiry):
    context = {"reference": enquiry.reference, "subject": enquiry.subject, "name": enquiry.full_name}
    logs = []
    for recipient in _internal_recipients():
        logs.append(send_email_notification("internal_new_enquiry", recipient, context))
    return logs

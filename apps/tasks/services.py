from datetime import datetime, time

from django.utils import timezone

from apps.core.services import generate_reference

from .models import StaffTask


def create_task(*, title, task_type, description="", application=None, customer=None,
                enquiry=None, ticket=None, branch=None, assigned_to=None, due_at=None,
                created_by=None, source_key=None, priority=StaffTask.Priority.MEDIUM):
    defaults = {
        "title": title,
        "task_type": task_type,
        "description": description,
        "application": application,
        "customer": customer,
        "enquiry": enquiry,
        "ticket": ticket,
        "branch": branch,
        "assigned_to": assigned_to,
        "due_at": due_at,
        "created_by": created_by,
        "priority": priority,
    }
    if source_key:
        task, created = StaffTask.objects.get_or_create(
            source_key=source_key,
            defaults=defaults,
        )
    else:
        task = StaffTask(
        title=title,
        task_type=task_type,
        description=description,
        application=application,
        customer=customer,
        enquiry=enquiry,
        ticket=ticket,
        branch=branch,
        assigned_to=assigned_to,
        due_at=due_at,
        created_by=created_by,
        priority=priority,
        )
        created = True

    if created:
        task.reference = generate_reference("KC-TASK", StaffTask)
        task.save()
    return task


def create_application_review_task(application):
    return create_task(
        title=f"Review application {application.reference}",
        task_type=StaffTask.Type.REVIEW_APPLICATION,
        description="Review the new application and record the next customer follow-up.",
        application=application,
        customer=application.customer,
        branch=application.preferred_branch or application.assigned_branch,
        assigned_to=application.assigned_officer,
        source_key=f"application:{application.pk}:review",
    )


def create_enquiry_response_task(enquiry):
    return create_task(
        title=f"Respond to enquiry {enquiry.reference}",
        task_type=StaffTask.Type.RESPOND_ENQUIRY,
        description="Review the enquiry and contact the customer.",
        enquiry=enquiry,
        branch=enquiry.preferred_branch,
        assigned_to=enquiry.assigned_to,
        source_key=f"enquiry:{enquiry.pk}:response",
    )


def create_ticket_response_task(ticket):
    return create_task(
        title=f"Respond to support ticket {ticket.reference}",
        task_type=StaffTask.Type.CUSTOMER_RESPONSE,
        description="Review the support request and send the customer an initial response.",
        customer=ticket.customer,
        application=ticket.related_application,
        ticket=ticket,
        branch=ticket.branch,
        assigned_to=ticket.assigned_officer,
        source_key=f"ticket:{ticket.pk}:response",
    )


def create_follow_up_task(follow_up):
    due_at = None
    if follow_up.next_follow_up_date:
        naive_due = datetime.combine(follow_up.next_follow_up_date, time(hour=9))
        due_at = timezone.make_aware(naive_due, timezone.get_current_timezone())
    return create_task(
        title=f"Follow up with customer on {follow_up.application.reference}",
        task_type=StaffTask.Type.CALL_CUSTOMER,
        description=follow_up.notes or "Complete the scheduled customer follow-up.",
        application=follow_up.application,
        customer=follow_up.application.customer,
        branch=follow_up.application.preferred_branch or follow_up.application.assigned_branch,
        assigned_to=follow_up.officer,
        due_at=due_at,
        created_by=follow_up.officer,
        source_key=f"follow-up:{follow_up.pk}",
    )

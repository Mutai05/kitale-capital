from .models import FormalComplaint, SupportTicket


def register_ticket_workflows(ticket: SupportTicket):
    if ticket.category == SupportTicket.Category.COMPLAINT:
        FormalComplaint.objects.get_or_create(ticket=ticket)

    from apps.tasks.services import create_ticket_response_task

    return create_ticket_response_task(ticket)

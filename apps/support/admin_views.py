from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.permissions import apply_branch_scope, can_manage_tickets
from apps.audit.models import AuditLog
from apps.audit.services import log_action
from apps.notifications.services import send_email_notification

from .forms import ComplaintDetailsForm, ComplaintEscalationForm, ComplaintResolutionForm
from .models import ComplaintEscalation, FormalComplaint, SupportMessage, SupportTicket


INDEPENDENT_REVIEW_ROLES = {
    User.Role.BRANCH_MANAGER,
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
}


def _require_complaint_access(request):
    if not request.user.is_authenticated or not can_manage_tickets(request.user):
        return redirect("administration:login")
    return None


def _accessible_complaints(user):
    queryset = FormalComplaint.objects.select_related(
        "ticket", "ticket__customer", "ticket__assigned_officer", "investigating_officer",
        "resolution_approved_by",
    )
    return apply_branch_scope(
        queryset,
        user,
        ("ticket__branch",),
        ("ticket__assigned_officer",),
    )


def complaints_list(request):
    guard = _require_complaint_access(request)
    if guard:
        return guard
    status = request.GET.get("status", "")
    query = request.GET.get("q", "").strip()
    complaints = _accessible_complaints(request.user)
    if status in dict(FormalComplaint.Status.choices):
        complaints = complaints.filter(status=status)
    if query:
        complaints = complaints.filter(
            Q(ticket__reference__icontains=query)
            | Q(ticket__name__icontains=query)
            | Q(ticket__subject__icontains=query)
        )
    return render(request, "administration/complaints/list.html", {
        "complaints": complaints[:100],
        "status_choices": FormalComplaint.Status.choices,
        "status_filter": status,
        "query": query,
    })


def complaint_detail(request, pk):
    guard = _require_complaint_access(request)
    if guard:
        return guard
    complaint = get_object_or_404(_accessible_complaints(request.user), pk=pk)
    ticket = complaint.ticket

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "save_investigation":
            form = ComplaintDetailsForm(
                request.POST,
                instance=complaint,
                ticket=ticket,
                user=request.user,
            )
            if form.is_valid():
                complaint = form.save(commit=False)
                if complaint.status in {FormalComplaint.Status.OPEN, FormalComplaint.Status.REOPENED}:
                    complaint.status = FormalComplaint.Status.INVESTIGATING
                complaint.save()
                log_action(
                    user=request.user,
                    action=AuditLog.Action.UPDATE,
                    description=f"Complaint investigation updated: {ticket.reference}",
                    obj=complaint,
                    request=request,
                )
                messages.success(request, "Complaint investigation details saved.")
            else:
                for error_list in form.errors.values():
                    for error in error_list:
                        messages.error(request, error)

        elif action == "escalate":
            form = ComplaintEscalationForm(request.POST)
            if complaint.status in {FormalComplaint.Status.RESOLVED, FormalComplaint.Status.CLOSED}:
                messages.error(request, "A resolved or closed complaint cannot be escalated.")
            elif form.is_valid():
                previous_department = complaint.responsible_department
                complaint.responsible_department = form.cleaned_data["to_department"]
                complaint.status = FormalComplaint.Status.ESCALATED
                complaint.save(update_fields=["responsible_department", "status", "updated_at"])
                ComplaintEscalation.objects.create(
                    complaint=complaint,
                    from_department=previous_department,
                    to_department=form.cleaned_data["to_department"],
                    reason=form.cleaned_data["reason"],
                    escalated_by=request.user,
                )
                ticket.status = SupportTicket.Status.ESCALATED
                ticket.save(update_fields=["status", "updated_at"])
                log_action(
                    user=request.user,
                    action=AuditLog.Action.STATUS_CHANGE,
                    description=f"Complaint {ticket.reference} escalated to {complaint.responsible_department}",
                    obj=complaint,
                    request=request,
                )
                messages.success(request, "Complaint escalation recorded.")
            else:
                for error_list in form.errors.values():
                    for error in error_list:
                        messages.error(request, error)

        elif action == "resolve":
            form = ComplaintResolutionForm(request.POST)
            if not request.user.is_superuser and request.user.role not in INDEPENDENT_REVIEW_ROLES:
                messages.error(request, "Only an independent manager may approve a complaint resolution.")
            elif complaint.investigating_officer_id == request.user.pk:
                messages.error(request, "The investigating officer cannot independently approve this resolution.")
            elif complaint.status not in {
                FormalComplaint.Status.INVESTIGATING,
                FormalComplaint.Status.ESCALATED,
                FormalComplaint.Status.REOPENED,
            }:
                messages.error(request, "The complaint must be under investigation before it can be resolved.")
            elif form.is_valid():
                resolution = form.cleaned_data["resolution"]
                complaint.status = FormalComplaint.Status.RESOLVED
                complaint.resolution = resolution
                complaint.resolution_date = timezone.now()
                complaint.resolution_approved_by = request.user
                complaint.save(update_fields=[
                    "status", "resolution", "resolution_date", "resolution_approved_by", "updated_at",
                ])
                ticket.status = SupportTicket.Status.RESOLVED
                ticket.resolved_at = timezone.now()
                ticket.save(update_fields=["status", "resolved_at", "updated_at"])
                SupportMessage.objects.create(
                    ticket=ticket,
                    author=request.user,
                    is_customer_message=False,
                    is_internal_note=False,
                    content=f"Complaint resolution: {resolution}",
                )
                if ticket.email:
                    notification = send_email_notification(
                        "complaint_resolution",
                        ticket.email,
                        {
                            "name": ticket.name,
                            "reference": ticket.reference,
                            "resolution": resolution,
                        },
                    )
                    if notification and notification.status == "sent":
                        complaint.customer_notified_at = timezone.now()
                        complaint.save(update_fields=["customer_notified_at", "updated_at"])
                    else:
                        messages.warning(request, "Resolution saved, but the customer email was not sent.")
                else:
                    messages.warning(request, "Resolution saved. No email address is available to notify the customer.")
                log_action(
                    user=request.user,
                    action=AuditLog.Action.STATUS_CHANGE,
                    description=f"Complaint {ticket.reference} resolved",
                    obj=complaint,
                    request=request,
                )
                messages.success(request, "Complaint resolution recorded.")
            else:
                for error_list in form.errors.values():
                    for error in error_list:
                        messages.error(request, error)

        elif action == "reopen":
            reason = request.POST.get("reason", "").strip()
            if not reason:
                messages.error(request, "A reason is required to reopen a complaint.")
            elif complaint.status not in {FormalComplaint.Status.RESOLVED, FormalComplaint.Status.CLOSED}:
                messages.error(request, "Only resolved or closed complaints can be reopened.")
            else:
                complaint.status = FormalComplaint.Status.REOPENED
                complaint.reopened_at = timezone.now()
                complaint.resolution_approved_by = None
                complaint.resolution_date = None
                complaint.save(update_fields=[
                    "status", "reopened_at", "resolution_approved_by", "resolution_date", "updated_at",
                ])
                ticket.status = SupportTicket.Status.REOPENED
                ticket.resolved_at = None
                ticket.closed_at = None
                ticket.save(update_fields=["status", "resolved_at", "closed_at", "updated_at"])
                SupportMessage.objects.create(
                    ticket=ticket,
                    author=request.user,
                    is_customer_message=False,
                    is_internal_note=True,
                    content=f"Complaint reopened: {reason}",
                )
                from apps.tasks.services import create_task
                create_task(
                    title=f"Follow up reopened complaint {ticket.reference}",
                    task_type="follow_up_complaint",
                    description=reason,
                    customer=ticket.customer,
                    application=ticket.related_application,
                    ticket=ticket,
                    branch=ticket.branch,
                    created_by=request.user,
                )
                log_action(
                    user=request.user,
                    action=AuditLog.Action.STATUS_CHANGE,
                    description=f"Complaint {ticket.reference} reopened",
                    obj=complaint,
                    request=request,
                )
                messages.success(request, "Complaint reopened for investigation.")

        elif action == "close":
            if complaint.status != FormalComplaint.Status.RESOLVED:
                messages.error(request, "Only resolved complaints can be closed.")
            elif complaint.investigating_officer_id == request.user.pk:
                messages.error(request, "The investigating officer cannot close their own complaint.")
            elif not request.user.is_superuser and request.user.role not in INDEPENDENT_REVIEW_ROLES:
                messages.error(request, "Only an independent manager may close a complaint.")
            else:
                complaint.status = FormalComplaint.Status.CLOSED
                complaint.closed_at = timezone.now()
                complaint.save(update_fields=["status", "closed_at", "updated_at"])
                ticket.status = SupportTicket.Status.CLOSED
                ticket.closed_at = timezone.now()
                ticket.save(update_fields=["status", "closed_at", "updated_at"])
                log_action(
                    user=request.user,
                    action=AuditLog.Action.STATUS_CHANGE,
                    description=f"Complaint {ticket.reference} closed",
                    obj=complaint,
                    request=request,
                )
                messages.success(request, "Complaint closed.")

        return redirect("administration:complaints:detail", pk=complaint.pk)

    return render(request, "administration/complaints/detail.html", {
        "complaint": complaint,
        "ticket": ticket,
        "messages_thread": ticket.messages.select_related("author").order_by("created_at"),
        "escalations": complaint.escalations.select_related("escalated_by"),
        "details_form": ComplaintDetailsForm(
            instance=complaint,
            ticket=ticket,
            user=request.user,
        ),
        "escalation_form": ComplaintEscalationForm(),
        "resolution_form": ComplaintResolutionForm(),
        "can_review_resolution": (
            (request.user.is_superuser or request.user.role in INDEPENDENT_REVIEW_ROLES)
            and complaint.investigating_officer_id != request.user.pk
        ),
    })

from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.permissions import apply_branch_scope, branch_scope
from apps.audit.models import AuditLog
from apps.audit.services import log_action
from apps.core.services import generate_reference

from .forms import StaffTaskForm
from .models import StaffTask


TASK_MANAGER_ROLES = {
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
    User.Role.BRANCH_MANAGER,
}

STATUS_TRANSITIONS = {
    StaffTask.Status.PENDING: {
        StaffTask.Status.IN_PROGRESS,
        StaffTask.Status.AWAITING_RESPONSE,
        StaffTask.Status.COMPLETED,
        StaffTask.Status.CANCELLED,
    },
    StaffTask.Status.IN_PROGRESS: {
        StaffTask.Status.AWAITING_RESPONSE,
        StaffTask.Status.COMPLETED,
        StaffTask.Status.CANCELLED,
    },
    StaffTask.Status.AWAITING_RESPONSE: {
        StaffTask.Status.IN_PROGRESS,
        StaffTask.Status.COMPLETED,
        StaffTask.Status.CANCELLED,
    },
    StaffTask.Status.COMPLETED: set(),
    StaffTask.Status.CANCELLED: set(),
}


def _require_staff(request):
    if not request.user.is_authenticated or not getattr(request.user, "is_admin_user", False):
        return redirect("administration:login")
    return None


def _can_manage_tasks(user):
    return user.is_superuser or user.role in TASK_MANAGER_ROLES


def _accessible_tasks(user):
    queryset = StaffTask.objects.select_related(
        "assigned_to", "created_by", "customer", "application", "enquiry", "ticket", "branch"
    )
    branch = branch_scope(user)
    if user.role == User.Role.BRANCH_MANAGER and branch is None:
        return queryset.none()
    queryset = apply_branch_scope(
        queryset,
        user,
        ("branch",),
        ("assigned_to", "created_by"),
    )
    if not _can_manage_tasks(user):
        queryset = queryset.filter(Q(assigned_to=user) | Q(created_by=user))
    return queryset


def task_list(request):
    guard = _require_staff(request)
    if guard:
        return guard

    queryset = _accessible_tasks(request.user)
    status = request.GET.get("status", "")
    priority = request.GET.get("priority", "")
    query = request.GET.get("q", "").strip()
    due = request.GET.get("due", "")
    if status in dict(StaffTask.Status.choices):
        queryset = queryset.filter(status=status)
    if priority in dict(StaffTask.Priority.choices):
        queryset = queryset.filter(priority=priority)
    if query:
        queryset = queryset.filter(
            Q(reference__icontains=query)
            | Q(title__icontains=query)
            | Q(customer__first_name__icontains=query)
            | Q(customer__last_name__icontains=query)
            | Q(application__reference__icontains=query)
        )
    now = timezone.now()
    if due == "overdue":
        queryset = queryset.filter(
            due_at__lt=now,
            status__in=[StaffTask.Status.PENDING, StaffTask.Status.IN_PROGRESS, StaffTask.Status.AWAITING_RESPONSE],
        )
    elif due == "today":
        queryset = queryset.filter(due_at__date=timezone.localdate())
    elif due == "upcoming":
        queryset = queryset.filter(due_at__gt=now)

    return render(request, "administration/tasks/list.html", {
        "tasks": queryset[:100],
        "status_choices": StaffTask.Status.choices,
        "priority_choices": StaffTask.Priority.choices,
        "status_filter": status,
        "priority_filter": priority,
        "query": query,
        "due_filter": due,
        "can_manage_tasks": _can_manage_tasks(request.user),
    })


def task_create(request):
    guard = _require_staff(request)
    if guard:
        return guard

    can_assign = _can_manage_tasks(request.user)
    if request.user.role == User.Role.BRANCH_MANAGER and branch_scope(request.user) is None:
        messages.error(request, "Your account must be assigned to a branch before managing tasks.")
        return redirect("administration:dashboard")
    if request.method == "POST":
        form = StaffTaskForm(request.POST, user=request.user, can_assign=can_assign)
        if form.is_valid():
            task = form.save(commit=False)
            task.created_by = request.user
            if task.application:
                task.customer = task.customer or task.application.customer
                task.branch = task.branch or task.application.preferred_branch or task.application.assigned_branch
            elif task.enquiry:
                task.branch = task.branch or task.enquiry.preferred_branch
            elif task.ticket:
                task.customer = task.customer or task.ticket.customer
                task.branch = task.branch or task.ticket.branch
            task.reference = generate_reference("KC-TASK", StaffTask)
            task.save()
            log_action(
                user=request.user,
                action=AuditLog.Action.CREATE,
                description=f"Task created: {task.reference} — {task.title}",
                obj=task,
                request=request,
            )
            if task.assigned_to_id:
                from apps.notifications.services_extra import notify_task_assigned
                notify_task_assigned(task)
            messages.success(request, f"Task {task.reference} created.")
            return redirect("administration:tasks:detail", pk=task.pk)
    else:
        initial = {}
        branch = branch_scope(request.user)
        if branch:
            initial["branch"] = branch
        form = StaffTaskForm(user=request.user, can_assign=can_assign, initial=initial)

    return render(request, "administration/tasks/form.html", {
        "form": form,
        "can_manage_tasks": can_assign,
    })


def task_detail(request, pk):
    guard = _require_staff(request)
    if guard:
        return guard

    task = get_object_or_404(_accessible_tasks(request.user), pk=pk)
    can_assign = _can_manage_tasks(request.user)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "save":
            form = StaffTaskForm(
                request.POST,
                instance=task,
                user=request.user,
                can_assign=can_assign,
            )
            if form.is_valid():
                previous_assignee_id = task.assigned_to_id
                task = form.save(commit=False)
                if task.application:
                    task.customer = task.customer or task.application.customer
                    task.branch = task.branch or task.application.preferred_branch or task.application.assigned_branch
                elif task.enquiry:
                    task.branch = task.branch or task.enquiry.preferred_branch
                elif task.ticket:
                    task.customer = task.customer or task.ticket.customer
                    task.branch = task.branch or task.ticket.branch
                task.save()
                log_action(
                    user=request.user,
                    action=AuditLog.Action.UPDATE,
                    description=f"Task updated: {task.reference}",
                    obj=task,
                    request=request,
                )
                if task.assigned_to_id and task.assigned_to_id != previous_assignee_id:
                    from apps.notifications.services_extra import notify_task_assigned
                    notify_task_assigned(task)
                messages.success(request, "Task updated.")
                return redirect("administration:tasks:detail", pk=task.pk)
            return render(request, "administration/tasks/detail.html", {
                "task": task,
                "form": form,
                "status_choices": StaffTask.Status.choices,
                "can_manage_tasks": can_assign,
                "can_update_status": task.assigned_to_id == request.user.pk or can_assign,
            })
        elif action == "status":
            new_status = request.POST.get("status", "")
            if new_status not in STATUS_TRANSITIONS.get(task.status, set()):
                messages.error(request, "That task status transition is not permitted.")
            elif task.assigned_to_id != request.user.pk and not can_assign:
                messages.error(request, "Only the assigned staff member or a task manager may update this task.")
            else:
                previous_status = task.status
                task.status = new_status
                if new_status == StaffTask.Status.COMPLETED:
                    task.completed_at = timezone.now()
                    task.outcome = request.POST.get("outcome", "").strip()
                elif new_status != StaffTask.Status.COMPLETED:
                    task.completed_at = None
                task.save(update_fields=["status", "completed_at", "outcome", "updated_at"])
                log_action(
                    user=request.user,
                    action=AuditLog.Action.STATUS_CHANGE,
                    description=f"Task {task.reference}: {previous_status} → {new_status}",
                    obj=task,
                    request=request,
                )
                messages.success(request, "Task status updated.")
                return redirect("administration:tasks:detail", pk=task.pk)
            if action == "status":
                return redirect("administration:tasks:detail", pk=task.pk)
        return redirect("administration:tasks:detail", pk=task.pk)

    form = StaffTaskForm(instance=task, user=request.user, can_assign=can_assign)
    return render(request, "administration/tasks/detail.html", {
        "task": task,
        "form": form,
        "status_choices": StaffTask.Status.choices,
        "can_manage_tasks": can_assign,
        "can_update_status": task.assigned_to_id == request.user.pk or can_assign,
    })

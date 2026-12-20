"""
reports/views.py — reporting and analytics for the administration dashboard.

All reports are computed from actual database records.
No hardcoded demonstration numbers.
Exports are CSV-only (no third-party Excel dependency).
"""

import csv
from datetime import datetime, time, timedelta

from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect
from django.db.models import Count, Sum, Q
from django.db.models.functions import TruncDate
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.permissions import apply_branch_scope
from apps.applications.models import LoanApplication
from apps.customers.models import Customer
from apps.products.models import Product
from apps.branches.models import Branch
from apps.support.models import SupportTicket
from apps.contact.models import ContactEnquiry
from apps.notifications.models import NotificationLog
from apps.audit.models import AuditLog


REPORT_ACCESS_ROLES = {
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
    User.Role.REPORTS_OFFICER,
    User.Role.BRANCH_MANAGER,
}
REPORT_EXPORT_ROLES = {
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
    User.Role.REPORTS_OFFICER,
}
NOTIFICATION_LOG_ROLES = REPORT_EXPORT_ROLES


def _require_admin(request):
    if not request.user.is_authenticated:
        return redirect("administration:login")
    if request.user.role not in REPORT_ACCESS_ROLES and not request.user.is_superuser:
        return HttpResponseForbidden("You do not have permission to access reports.")
    return None


def _date_range(request):
    today = timezone.now().date()
    since_raw = request.GET.get("since", "")
    until_raw = request.GET.get("until", "")
    try:
        since = datetime.strptime(since_raw, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        since = today - timedelta(days=30)
    try:
        until = datetime.strptime(until_raw, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        until = today
    return since, until


def _date_bounds(since, until):
    tz = timezone.get_current_timezone()
    start = timezone.make_aware(datetime.combine(since, time.min), tz)
    end = timezone.make_aware(datetime.combine(until + timedelta(days=1), time.min), tz)
    return start, end


def _scoped_applications(user):
    queryset = apply_branch_scope(
        LoanApplication.objects,
        user,
        ("preferred_branch", "assigned_branch"),
        ("assigned_officer",),
    )
    if user.role == User.Role.APPLICATION_OFFICER:
        queryset = queryset.filter(assigned_officer=user)
    return queryset


def _scoped_customers(user):
    queryset = apply_branch_scope(
        Customer.objects,
        user,
        (
            "preferred_branch",
            "applications__preferred_branch",
            "applications__assigned_branch",
        ),
        ("assigned_officer", "applications__assigned_officer"),
    )
    if user.role == User.Role.APPLICATION_OFFICER:
        queryset = queryset.filter(
            Q(assigned_officer=user) | Q(applications__assigned_officer=user)
        ).distinct()
    return queryset


def _scoped_tickets(user):
    return apply_branch_scope(
        SupportTicket.objects,
        user,
        ("branch",),
        ("assigned_officer",),
    )


def _scoped_enquiries(user):
    return apply_branch_scope(
        ContactEnquiry.objects,
        user,
        ("preferred_branch",),
        ("assigned_to",),
    )


def _can_export_reports(user):
    return user.is_superuser or user.role in REPORT_EXPORT_ROLES


def _csv_safe(value):
    if isinstance(value, str) and value.lstrip(" \t\r\n").startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


# ── Overview ─────────────────────────────────────────────────────────────────

def overview(request):
    guard = _require_admin(request)
    if guard:
        return guard

    since, until = _date_range(request)
    since_dt, until_exclusive = _date_bounds(since, until)

    apps = _scoped_applications(request.user).filter(
        submitted_at__gte=since_dt,
        submitted_at__lt=until_exclusive,
    )
    customers = _scoped_customers(request.user).filter(
        created_at__gte=since_dt,
        created_at__lt=until_exclusive,
    )
    enquiries = _scoped_enquiries(request.user).filter(
        created_at__gte=since_dt,
        created_at__lt=until_exclusive,
    )
    tickets = _scoped_tickets(request.user).filter(
        created_at__gte=since_dt,
        created_at__lt=until_exclusive,
    )

    status_breakdown = list(
        apps.values("status").annotate(count=Count("pk")).order_by("-count")
    )
    product_breakdown = list(
        apps.values("product__name").annotate(count=Count("pk"), volume=Sum("requested_amount"))
        .order_by("-count")[:10]
    )
    branch_breakdown = list(
        apps.values("preferred_branch__name", "preferred_branch__town")
        .annotate(count=Count("pk")).order_by("-count")[:10]
    )
    daily_trend = list(
        apps.annotate(day=TruncDate("submitted_at"))
        .values("day").annotate(count=Count("pk")).order_by("day")
    )

    ctx = {
        "since": since,
        "until": until,
        "total_applications": apps.count(),
        "total_customers": customers.count(),
        "total_enquiries": enquiries.count(),
        "total_tickets": tickets.count(),
        "total_requested": apps.aggregate(v=Sum("requested_amount"))["v"] or 0,
        "status_breakdown": status_breakdown,
        "product_breakdown": product_breakdown,
        "branch_breakdown": branch_breakdown,
        "daily_trend": daily_trend,
        "open_tickets": _scoped_tickets(request.user).exclude(
            status__in=[SupportTicket.Status.RESOLVED, SupportTicket.Status.CLOSED]
        ).count(),
        "pending_applications": apps.filter(
            status__in=["new", "contact_pending"]
        ).count(),
    }
    return render(request, "administration/reports/overview.html", ctx)


# ── Application report ────────────────────────────────────────────────────────

def applications_report(request):
    guard = _require_admin(request)
    if guard:
        return guard

    since, until = _date_range(request)
    since_dt, until_exclusive = _date_bounds(since, until)

    apps = _scoped_applications(request.user).filter(
        submitted_at__gte=since_dt,
        submitted_at__lt=until_exclusive,
    ).select_related("product", "preferred_branch", "assigned_officer", "customer")

    if "export" in request.GET:
        if not _can_export_reports(request.user):
            return HttpResponseForbidden("You do not have permission to export identifiable reports.")
        return _export_applications_csv(apps)

    return render(request, "administration/reports/applications.html", {
        "since": since,
        "until": until,
        "applications": apps.order_by("-submitted_at"),
        "total": apps.count(),
        "total_requested": apps.aggregate(v=Sum("requested_amount"))["v"] or 0,
        "by_status": list(apps.values("status").annotate(c=Count("pk")).order_by("-c")),
        "by_product": list(
            apps.values("product__name")
            .annotate(c=Count("pk"), vol=Sum("requested_amount"))
            .order_by("-c")[:10]
        ),
    })


def _export_applications_csv(qs) -> HttpResponse:
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="applications_export.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Reference", "Date", "First Name", "Last Name", "Phone", "Email",
        "Product", "Requested Amount", "Repayment Months",
        "Status", "Channel", "Assigned Officer", "Preferred Branch",
    ])
    for app in qs:
        writer.writerow([
            app.reference,
            app.submitted_at.strftime("%Y-%m-%d %H:%M"),
            _csv_safe(app.first_name),
            _csv_safe(app.last_name),
            _csv_safe(app.phone),
            _csv_safe(app.email),
            _csv_safe(app.product.name if app.product else ""),
            str(app.requested_amount),
            app.repayment_period,
            _csv_safe(app.status),
            _csv_safe(app.channel),
            _csv_safe(app.assigned_officer.get_full_name() if app.assigned_officer else ""),
            _csv_safe(app.preferred_branch.name if app.preferred_branch else ""),
        ])
    return response


# ── Customer report ───────────────────────────────────────────────────────────

def customers_report(request):
    guard = _require_admin(request)
    if guard:
        return guard

    since, until = _date_range(request)
    since_dt, until_exclusive = _date_bounds(since, until)

    customers = _scoped_customers(request.user).filter(
        created_at__gte=since_dt,
        created_at__lt=until_exclusive,
    )
    if "export" in request.GET:
        if not _can_export_reports(request.user):
            return HttpResponseForbidden("You do not have permission to export identifiable reports.")
        return _export_customers_csv(customers)

    return render(request, "administration/reports/customers.html", {
        "since": since,
        "until": until,
        "total": customers.count(),
        "by_type": list(customers.values("customer_type").annotate(c=Count("pk")).order_by("-c")),
        "by_county": list(customers.values("county").annotate(c=Count("pk")).order_by("-c")[:10]),
    })


def _export_customers_csv(qs) -> HttpResponse:
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="customers_export.csv"'
    writer = csv.writer(response)
    writer.writerow(["Customer Number", "Full Name", "Phone", "Email",
                     "County", "Town", "Customer Type", "Status", "Registered"])
    for c in qs:
        writer.writerow([
            _csv_safe(c.customer_number), _csv_safe(c.get_full_name()),
            _csv_safe(c.phone), _csv_safe(c.email),
            _csv_safe(c.county), _csv_safe(c.town), _csv_safe(c.customer_type), _csv_safe(c.status),
            c.created_at.strftime("%Y-%m-%d"),
        ])
    return response


# ── Support report ────────────────────────────────────────────────────────────

def support_report(request):
    guard = _require_admin(request)
    if guard:
        return guard

    since, until = _date_range(request)
    since_dt, until_exclusive = _date_bounds(since, until)

    tickets = _scoped_tickets(request.user).filter(
        created_at__gte=since_dt,
        created_at__lt=until_exclusive,
    )
    return render(request, "administration/reports/support.html", {
        "since": since,
        "until": until,
        "total": tickets.count(),
        "by_status": list(tickets.values("status").annotate(c=Count("pk")).order_by("-c")),
        "by_category": list(tickets.values("category").annotate(c=Count("pk")).order_by("-c")),
        "by_priority": list(tickets.values("priority").annotate(c=Count("pk")).order_by("-c")),
        "open": tickets.filter(status=SupportTicket.Status.OPEN).count(),
        "resolved": tickets.filter(status=SupportTicket.Status.RESOLVED).count(),
    })


# ── Audit log viewer ──────────────────────────────────────────────────────────

def audit_log(request):
    guard = _require_admin(request)
    if guard:
        return guard

    # Only super-admins and system-admins may read audit logs
    if request.user.role not in (User.Role.SUPER_ADMIN, User.Role.SYSTEM_ADMIN):
        from django.contrib import messages as _m
        _m.error(request, "Audit log access is restricted to system administrators.")
        return redirect("administration:dashboard")

    from django.core.paginator import Paginator
    qs = AuditLog.objects.select_related("user").order_by("-created_at")
    action = request.GET.get("action", "")
    if action:
        qs = qs.filter(action=action)
    paginator = Paginator(qs, 50)
    page = paginator.get_page(request.GET.get("page", 1))
    return render(request, "administration/reports/audit.html", {
        "page_obj": page,
        "logs": page.object_list,
        "action_choices": AuditLog.Action.choices,
        "action_filter": action,
    })


# ── Notification log viewer ───────────────────────────────────────────────────

def notification_log(request):
    guard = _require_admin(request)
    if guard:
        return guard
    if request.user.role not in NOTIFICATION_LOG_ROLES and not request.user.is_superuser:
        return HttpResponseForbidden("You do not have permission to view notification logs.")

    from django.core.paginator import Paginator
    qs = NotificationLog.objects.select_related("template").order_by("-created_at")
    status = request.GET.get("status", "")
    if status:
        qs = qs.filter(status=status)
    paginator = Paginator(qs, 50)
    page = paginator.get_page(request.GET.get("page", 1))
    return render(request, "administration/reports/notifications.html", {
        "page_obj": page,
        "logs": page.object_list,
        "status_choices": NotificationLog.Status.choices,
        "status_filter": status,
    })

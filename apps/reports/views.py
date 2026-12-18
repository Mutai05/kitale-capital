"""
reports/views.py — reporting and analytics for the administration dashboard.

All reports are computed from actual database records.
No hardcoded demonstration numbers.
Exports are CSV-only (no third-party Excel dependency).
"""

import csv
from datetime import datetime, timedelta

from django.http import HttpResponse, StreamingHttpResponse
from django.shortcuts import render, redirect
from django.db.models import Count, Sum, Q
from django.utils import timezone

from apps.accounts.models import User
from apps.applications.models import LoanApplication
from apps.customers.models import Customer
from apps.products.models import Product
from apps.branches.models import Branch
from apps.support.models import SupportTicket
from apps.contact.models import ContactEnquiry
from apps.notifications.models import NotificationLog
from apps.audit.models import AuditLog


def _require_admin(request):
    if not request.user.is_authenticated or not getattr(request.user, "is_admin_user", False):
        return redirect("administration:login")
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


# ── Overview ─────────────────────────────────────────────────────────────────

def overview(request):
    guard = _require_admin(request)
    if guard:
        return guard

    since, until = _date_range(request)
    until_dt = timezone.datetime(until.year, until.month, until.day, 23, 59, 59,
                                  tzinfo=timezone.get_current_timezone())
    since_dt = timezone.datetime(since.year, since.month, since.day,
                                  tzinfo=timezone.get_current_timezone())

    apps = LoanApplication.objects.filter(submitted_at__gte=since_dt, submitted_at__lte=until_dt)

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
        apps.extra(select={"day": "date(submitted_at)"})
        .values("day").annotate(count=Count("pk")).order_by("day")
    )

    ctx = {
        "since": since,
        "until": until,
        "total_applications": apps.count(),
        "total_customers": Customer.objects.filter(created_at__gte=since_dt).count(),
        "total_enquiries": ContactEnquiry.objects.filter(created_at__gte=since_dt).count(),
        "total_tickets": SupportTicket.objects.filter(created_at__gte=since_dt).count(),
        "total_requested": apps.aggregate(v=Sum("requested_amount"))["v"] or 0,
        "status_breakdown": status_breakdown,
        "product_breakdown": product_breakdown,
        "branch_breakdown": branch_breakdown,
        "daily_trend": daily_trend,
        "open_tickets": SupportTicket.objects.filter(status=SupportTicket.Status.OPEN).count(),
        "pending_applications": LoanApplication.objects.filter(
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
    until_dt = timezone.datetime(until.year, until.month, until.day, 23, 59, 59,
                                  tzinfo=timezone.get_current_timezone())
    since_dt = timezone.datetime(since.year, since.month, since.day,
                                  tzinfo=timezone.get_current_timezone())

    apps = LoanApplication.objects.filter(
        submitted_at__gte=since_dt, submitted_at__lte=until_dt
    ).select_related("product", "preferred_branch", "assigned_officer", "customer")

    if "export" in request.GET:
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
            app.first_name,
            app.last_name,
            app.phone,
            app.email,
            app.product.name if app.product else "",
            str(app.requested_amount),
            app.repayment_period,
            app.status,
            app.channel,
            app.assigned_officer.get_full_name() if app.assigned_officer else "",
            app.preferred_branch.name if app.preferred_branch else "",
        ])
    return response


# ── Customer report ───────────────────────────────────────────────────────────

def customers_report(request):
    guard = _require_admin(request)
    if guard:
        return guard

    since, until = _date_range(request)
    since_dt = timezone.datetime(since.year, since.month, since.day,
                                  tzinfo=timezone.get_current_timezone())

    customers = Customer.objects.filter(created_at__gte=since_dt)
    if "export" in request.GET:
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
            c.customer_number, c.get_full_name(), c.phone, c.email,
            c.county, c.town, c.customer_type, c.status,
            c.created_at.strftime("%Y-%m-%d"),
        ])
    return response


# ── Support report ────────────────────────────────────────────────────────────

def support_report(request):
    guard = _require_admin(request)
    if guard:
        return guard

    since, until = _date_range(request)
    since_dt = timezone.datetime(since.year, since.month, since.day,
                                  tzinfo=timezone.get_current_timezone())

    tickets = SupportTicket.objects.filter(created_at__gte=since_dt)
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

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseNotAllowed
from django.db.models import Count, Q
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme


def administration_login(request):
    if request.user.is_authenticated and getattr(request.user, "is_admin_user", False):
        return redirect("administration:dashboard")

    if request.method == "POST":
        from apps.core.ratelimit import rate_limit
        if rate_limit(request, "admin_login", limit=10, window=300):
            messages.error(request, "Too many login attempts. Please wait 5 minutes before trying again.")
            return render(request, "administration/login.html")

        email = request.POST.get("email")
        password = request.POST.get("password")
        user = authenticate(request, email=email, password=password)
        if user and getattr(user, "is_admin_user", False):
            candidate_next = request.POST.get("next") or "/administration/"
            if not url_has_allowed_host_and_scheme(
                candidate_next,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                candidate_next = "/administration/"
            # If 2FA is enabled, do not complete login yet — stage it
            if user.totp_enabled:
                request.session[__import__("apps.accounts.totp_views", fromlist=["PENDING_2FA_SESSION_KEY"]).PENDING_2FA_SESSION_KEY] = user.pk
                request.session["kc_pending_2fa_next"] = candidate_next
                return redirect("administration:totp_verify")
            login(request, user)
            return redirect(candidate_next)
        messages.error(request, "Invalid credentials or insufficient permissions.")

    return render(request, "administration/login.html")


def administration_logout(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    logout(request)
    return redirect("administration:login")


def administration_dashboard(request):
    if not request.user.is_authenticated:
        return redirect("administration:login")
    if not getattr(request.user, "is_admin_user", False):
        return redirect("administration:login")

    from apps.applications.models import LoanApplication
    from apps.customers.models import Customer
    from apps.support.models import SupportTicket
    from apps.branches.models import Branch
    from apps.products.models import Product
    from django.db.models import Count
    from django.utils import timezone
    from datetime import timedelta
    from django.db.models.functions import TruncDate
    from apps.accounts.permissions import apply_branch_scope
    from apps.accounts.models import User
    from apps.accounts.permissions import can_manage_tickets

    applications = apply_branch_scope(
        LoanApplication.objects,
        request.user,
        ("preferred_branch", "assigned_branch"),
        ("assigned_officer",),
    )
    customers = apply_branch_scope(
        Customer.objects,
        request.user,
        (
            "preferred_branch",
            "applications__preferred_branch",
            "applications__assigned_branch",
        ),
        ("assigned_officer", "applications__assigned_officer"),
    )
    tickets = apply_branch_scope(
        SupportTicket.objects,
        request.user,
        ("branch",),
        ("assigned_officer",),
    )
    if request.user.role == User.Role.APPLICATION_OFFICER:
        applications = applications.filter(assigned_officer=request.user)
        customers = customers.filter(
            Q(assigned_officer=request.user) | Q(applications__assigned_officer=request.user)
        ).distinct()

    total_customers = customers.count()
    new_applications = applications.filter(status=LoanApplication.Status.NEW).count()
    pending_followups = applications.filter(status=LoanApplication.Status.CONTACT_PENDING).count()
    open_tickets = tickets.exclude(
        status__in=[SupportTicket.Status.RESOLVED, SupportTicket.Status.CLOSED]
    ).count()
    active_products = Product.objects.filter(status=Product.Status.PUBLISHED).count()
    active_branches = apply_branch_scope(
        Branch.objects.filter(is_active=True),
        request.user,
        ("pk",),
    ).count()

    # Status chart data
    status_raw = list(
        applications.values("status").annotate(count=Count("pk")).order_by("-count")
    )
    total_apps = sum(r["count"] for r in status_raw) or 1
    status_labels = dict(LoanApplication.Status.choices)
    status_chart = [
        {
            **r,
            "label": status_labels.get(r["status"], r["status"]),
            "pct": round(r["count"] / total_apps * 100),
        }
        for r in status_raw
    ]

    # Top products (30 days)
    since_30 = timezone.now() - timedelta(days=30)
    prod_raw = list(
        applications.filter(submitted_at__gte=since_30)
        .values("product__name").annotate(count=Count("pk")).order_by("-count")[:6]
    )
    max_prod = prod_raw[0]["count"] if prod_raw else 1
    product_chart = [
        {**r, "pct": round(r["count"] / max_prod * 100)}
        for r in prod_raw
    ]

    # 7-day daily trend
    today = timezone.localdate()
    first_day = today - timedelta(days=6)
    daily_counts = dict(
        applications.filter(submitted_at__date__range=(first_day, today))
        .annotate(day=TruncDate("submitted_at"))
        .values("day")
        .annotate(count=Count("pk"))
        .values_list("day", "count")
    )
    daily_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = daily_counts.get(day, 0)
        daily_data.append({"label": day.strftime("%a"), "count": count})
    max_day = max((d["count"] for d in daily_data), default=1) or 1
    daily_trend = [
        {**d, "bar_pct": round(d["count"] / max_day * 100)}
        for d in daily_data
    ]
    daily_trend_total = sum(d["count"] for d in daily_data)

    return render(request, "administration/dashboard/index.html", {
        "total_customers": total_customers,
        "new_applications": new_applications,
        "pending_followups": pending_followups,
        "open_tickets": open_tickets,
        "active_products": active_products,
        "active_branches": active_branches,
        "status_chart": status_chart,
        "product_chart": product_chart,
        "daily_trend": daily_trend,
        "daily_trend_total": daily_trend_total,
        "recent_applications": (
            applications.select_related("product", "preferred_branch")
            .order_by("-submitted_at")[:10]
            if request.user.role != User.Role.REPORTS_OFFICER
            else LoanApplication.objects.none()
        ),
        "can_view_applications": request.user.role in {
            User.Role.SUPER_ADMIN,
            User.Role.SYSTEM_ADMIN,
            User.Role.PRODUCT_MANAGER,
            User.Role.APPLICATION_OFFICER,
            User.Role.BRANCH_MANAGER,
        } or request.user.is_superuser,
        "can_view_customers": request.user.role in {
            User.Role.SUPER_ADMIN,
            User.Role.SYSTEM_ADMIN,
            User.Role.BRANCH_MANAGER,
            User.Role.APPLICATION_OFFICER,
            User.Role.PRODUCT_MANAGER,
            User.Role.CUSTOMER_SUPPORT,
        } or request.user.is_superuser,
        "can_manage_support": can_manage_tickets(request.user),
    })

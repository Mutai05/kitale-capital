from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from django.conf import settings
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
            # If 2FA is enabled, do not complete login yet — stage it
            if user.totp_enabled:
                request.session[__import__("apps.accounts.totp_views", fromlist=["PENDING_2FA_SESSION_KEY"]).PENDING_2FA_SESSION_KEY] = user.pk
                candidate_next = request.POST.get("next") or "/administration/"
                if not url_has_allowed_host_and_scheme(
                    candidate_next,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure(),
                ):
                    candidate_next = "administration:dashboard"
                request.session["kc_pending_2fa_next"] = candidate_next
                return redirect("administration:totp_verify")
            login(request, user)
            next_url = request.POST.get("next") or "administration:dashboard"
            return redirect(next_url)
        messages.error(request, "Invalid credentials or insufficient permissions.")

    return render(request, "administration/login.html")


def administration_logout(request):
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
    from django.db.models import Count, Sum
    from django.utils import timezone
    from datetime import timedelta

    # KPIs
    total_customers = Customer.objects.count()
    new_applications = LoanApplication.objects.filter(status=LoanApplication.Status.NEW).count()
    pending_followups = LoanApplication.objects.filter(status=LoanApplication.Status.CONTACT_PENDING).count()
    open_tickets = SupportTicket.objects.filter(status=SupportTicket.Status.OPEN).count()
    active_products = Product.objects.filter(status=Product.Status.PUBLISHED).count()
    active_branches = Branch.objects.filter(is_active=True).count()

    # Status chart data
    status_raw = list(
        LoanApplication.objects.values("status").annotate(count=Count("pk")).order_by("-count")
    )
    total_apps = sum(r["count"] for r in status_raw) or 1
    status_chart = [
        {**r, "pct": round(r["count"] / total_apps * 100)}
        for r in status_raw
    ]

    # Top products (30 days)
    since_30 = timezone.now() - timedelta(days=30)
    prod_raw = list(
        LoanApplication.objects.filter(submitted_at__gte=since_30)
        .values("product__name").annotate(count=Count("pk")).order_by("-count")[:6]
    )
    max_prod = prod_raw[0]["count"] if prod_raw else 1
    product_chart = [
        {**r, "pct": round(r["count"] / max_prod * 100)}
        for r in prod_raw
    ]

    # 7-day daily trend
    today = timezone.now().date()
    daily_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = LoanApplication.objects.filter(
            submitted_at__date=day
        ).count()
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
        "recent_applications": LoanApplication.objects.select_related(
            "product", "preferred_branch"
        ).order_by("-submitted_at")[:10],
    })

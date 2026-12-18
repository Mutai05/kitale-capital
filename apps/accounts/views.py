from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone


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

    ctx = {
        "total_customers": Customer.objects.count(),
        "new_applications": LoanApplication.objects.filter(status=LoanApplication.Status.NEW).count(),
        "pending_followups": LoanApplication.objects.filter(status=LoanApplication.Status.CONTACT_PENDING).count(),
        "open_tickets": SupportTicket.objects.filter(status=SupportTicket.Status.OPEN).count(),
        "active_products": Product.objects.filter(status=Product.Status.PUBLISHED).count(),
        "active_branches": Branch.objects.filter(is_active=True).count(),
        "recent_applications": LoanApplication.objects.select_related(
            "product", "preferred_branch", "assigned_officer"
        ).order_by("-submitted_at")[:10],
    }
    return render(request, "administration/dashboard/index.html", ctx)

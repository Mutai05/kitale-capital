"""
portal/views.py — Customer self-service portal.

Authentication: phone number + password (OTP flow reserved for Phase 9
SMS integration). Current auth is password-only after registration.
"""

import secrets
import logging
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from django.utils import timezone

from apps.customers.models import Customer
from apps.applications.models import LoanApplication, ApplicationActivity
from apps.support.models import SupportTicket, SupportMessage
from apps.core.services import generate_reference, get_client_ip
from apps.core.ratelimit import rate_limit, rate_limit_response

from .models import PortalAccount, PortalOTP


SESSION_KEY = "kc_portal_account"
PORTAL_RESET_ACCOUNT_KEY = "portal_reset_account"
PORTAL_RESET_OTP_KEY = "portal_reset_otp"
PORTAL_VERIFY_ACCOUNT_KEY = "portal_verify_account"
PORTAL_VERIFY_OTP_KEY = "portal_verify_otp"
logger = logging.getLogger(__name__)


def _send_portal_verification(account, code):
    message = f"Your Kitale Capital verification code is {code}. It expires in 15 minutes."
    if account.email:
        from django.core.mail import send_mail
        from django.conf import settings
        try:
            send_mail(
                "Kitale Capital phone verification",
                message,
                settings.DEFAULT_FROM_EMAIL,
                [account.email],
                fail_silently=False,
            )
        except Exception as exc:
            logger.warning("Portal verification email failed for account %s: %s", account.pk, exc)
    else:
        from apps.notifications.sms import send_sms
        send_sms(account.phone, message)


# ── Auth helpers ──────────────────────────────────────────────────────────────

def _get_portal_account(request):
    pk = request.session.get(SESSION_KEY)
    if not pk:
        return None
    try:
        return PortalAccount.objects.select_related("customer").get(pk=pk, status=PortalAccount.Status.ACTIVE)
    except PortalAccount.DoesNotExist:
        return None


def _login_required_portal(request):
    if _get_portal_account(request) is None:
        return redirect("portal:login")
    return None


# ══════════════════════════════════════════════════════════════════════════════
# REGISTRATION & AUTHENTICATION
# ══════════════════════════════════════════════════════════════════════════════

def portal_register(request):
    """
    Customer self-registration.
    Matches the submitted phone number against an existing CRM Customer record.
    If no CRM record exists the portal account cannot be created —
    the customer must submit an application enquiry first.
    """
    if _get_portal_account(request):
        return redirect("portal:dashboard")

    if request.method == "POST":
        if rate_limit(request, "portal_register", limit=5, window=300):
            return rate_limit_response("the registration form")

        phone = request.POST.get("phone", "").strip()
        password = request.POST.get("password", "").strip()
        confirm = request.POST.get("confirm_password", "").strip()

        errors = {}
        if not phone:
            errors["phone"] = "Phone number is required."
        if len(password) < 8:
            errors["password"] = "Password must be at least 8 characters."
        if password != confirm:
            errors["confirm_password"] = "Passwords do not match."

        if not errors:
            customer = Customer.objects.filter(phone=phone).first()
            if not customer:
                errors["phone"] = (
                    "No account was found for this phone number. "
                    "Please submit a loan enquiry first — we will create your account."
                )

        if not errors:
            if PortalAccount.objects.filter(phone=phone).exists():
                errors["phone"] = "A portal account already exists for this number. Please log in."

        if not errors:
            with transaction.atomic():
                account = PortalAccount(
                    customer=customer,
                    phone=phone,
                    email=customer.email,
                    is_verified=False,
                    status=PortalAccount.Status.PENDING_VERIFICATION,
                )
                account.set_password(password)
                account.save()
                PortalOTP.objects.filter(
                    account=account,
                    purpose="verify_phone",
                    is_used=False,
                ).update(is_used=True)
                code = f"{secrets.randbelow(1000000):06d}"
                otp = PortalOTP.objects.create(
                    account=account,
                    code=code,
                    purpose="verify_phone",
                    expires_at=timezone.now() + timedelta(minutes=15),
                )
                _send_portal_verification(account, code)
            request.session[PORTAL_VERIFY_ACCOUNT_KEY] = account.pk
            request.session[PORTAL_VERIFY_OTP_KEY] = otp.pk
            messages.info(request, "Enter the verification code sent to your registered contact.")
            return redirect("portal:register_verify")

        return render(request, "portal/register.html", {"errors": errors, "phone": phone})

    return render(request, "portal/register.html", {})


def portal_register_verify(request):
    account_pk = request.session.get(PORTAL_VERIFY_ACCOUNT_KEY)
    otp_pk = request.session.get(PORTAL_VERIFY_OTP_KEY)
    if not account_pk or not otp_pk:
        return redirect("portal:register")

    if request.method == "POST":
        code = request.POST.get("code", "").strip()
        account = PortalAccount.objects.filter(
            pk=account_pk,
            status=PortalAccount.Status.PENDING_VERIFICATION,
        ).first()
        otp = PortalOTP.objects.filter(
            pk=otp_pk,
            account=account,
            purpose="verify_phone",
            is_used=False,
        ).first()
        if not otp or not otp.is_valid() or otp.code != code:
            messages.error(request, "The verification code is invalid or has expired.")
        else:
            otp.is_used = True
            otp.save(update_fields=["is_used"])
            account.is_verified = True
            account.status = PortalAccount.Status.ACTIVE
            account.save(update_fields=["is_verified", "status", "updated_at"])
            request.session.pop(PORTAL_VERIFY_ACCOUNT_KEY, None)
            request.session.pop(PORTAL_VERIFY_OTP_KEY, None)
            request.session[SESSION_KEY] = account.pk
            messages.success(request, f"Welcome, {account.customer.first_name}! Your portal account is ready.")
            return redirect("portal:dashboard")

    return render(request, "portal/register_verify.html", {})


def portal_login(request):
    if _get_portal_account(request):
        return redirect("portal:dashboard")

    if request.method == "POST":
        if rate_limit(request, "portal_login", limit=10, window=300):
            return rate_limit_response("the portal login")

        phone = request.POST.get("phone", "").strip()
        password = request.POST.get("password", "").strip()
        account = PortalAccount.objects.filter(phone=phone).first()

        if account and account.is_active and account.check_password(password):
            account.last_login = timezone.now()
            account.save(update_fields=["last_login"])
            request.session[SESSION_KEY] = account.pk
            return redirect("portal:dashboard")

        messages.error(request, "Invalid phone number or password.")

    return render(request, "portal/login.html", {})


def portal_logout(request):
    request.session.pop(SESSION_KEY, None)
    return redirect("portal:login")


def portal_password_reset_request(request):
    """Step 1: customer enters their phone number."""
    if request.method == "POST":
        phone = request.POST.get("phone", "").strip()
        account = PortalAccount.objects.filter(phone=phone).first()
        if account:
            PortalOTP.objects.filter(
                account=account,
                purpose="password_reset",
                is_used=False,
            ).update(is_used=True)
            code = f"{secrets.randbelow(1000000):06d}"
            otp = PortalOTP.objects.create(
                account=account,
                code=code,
                purpose="password_reset",
                expires_at=timezone.now() + timedelta(minutes=15),
            )
            request.session[PORTAL_RESET_ACCOUNT_KEY] = account.pk
            request.session[PORTAL_RESET_OTP_KEY] = otp.pk

            message = f"Your Kitale Capital password reset code is {code}. It expires in 15 minutes."
            if account.email:
                from django.core.mail import send_mail
                from django.conf import settings
                try:
                    send_mail(
                        "Kitale Capital password reset",
                        message,
                        settings.DEFAULT_FROM_EMAIL,
                        [account.email],
                        fail_silently=False,
                    )
                except Exception as exc:
                    logger.warning("Portal password reset email failed for account %s: %s", account.pk, exc)
            else:
                from apps.notifications.sms import send_sms
                send_sms(account.phone, message)
        # Always show the same message to avoid user enumeration
        messages.info(request, "If a portal account exists for that number, a reset code has been sent. Enter it below.")
        return redirect("portal:password_reset_confirm")
    return render(request, "portal/password_reset.html", {})


def portal_password_reset_confirm(request):
    """Step 2: verify the one-time reset code before changing the password."""
    account_pk = request.session.get(PORTAL_RESET_ACCOUNT_KEY)
    otp_pk = request.session.get(PORTAL_RESET_OTP_KEY)
    if not account_pk:
        return redirect("portal:password_reset")
    if not otp_pk:
        return redirect("portal:password_reset")

    if request.method == "POST":
        code = request.POST.get("code", "").strip()
        password = request.POST.get("password", "").strip()
        confirm = request.POST.get("confirm_password", "").strip()
        if len(password) < 8:
            messages.error(request, "Password must be at least 8 characters.")
        elif password != confirm:
            messages.error(request, "Passwords do not match.")
        else:
            account = PortalAccount.objects.filter(pk=account_pk).first()
            otp = PortalOTP.objects.filter(
                pk=otp_pk,
                account=account,
                purpose="password_reset",
                is_used=False,
            ).first()
            if not otp or not otp.is_valid() or otp.code != code:
                messages.error(request, "The reset code is invalid or has expired.")
            elif account:
                otp.is_used = True
                otp.save(update_fields=["is_used"])
                account.set_password(password)
                account.save()
                request.session.pop(PORTAL_RESET_ACCOUNT_KEY, None)
                request.session.pop(PORTAL_RESET_OTP_KEY, None)
                messages.success(request, "Password updated. Please log in.")
                return redirect("portal:login")

    return render(request, "portal/password_reset_confirm.html", {})


# ══════════════════════════════════════════════════════════════════════════════
# DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════

def portal_dashboard(request):
    guard = _login_required_portal(request)
    if guard:
        return guard

    account = _get_portal_account(request)
    customer = account.customer

    recent_applications = LoanApplication.objects.filter(
        customer=customer
    ).select_related("product").prefetch_related("documents").order_by("-submitted_at")[:5]

    open_tickets = SupportTicket.objects.filter(
        customer=customer
    ).exclude(status=SupportTicket.Status.CLOSED).order_by("-created_at")[:5]
    open_ticket_count = SupportTicket.objects.filter(
        customer=customer
    ).exclude(status=SupportTicket.Status.CLOSED).count()

    return render(request, "portal/dashboard.html", {
        "account": account,
        "customer": customer,
        "recent_applications": recent_applications,
        "open_tickets": open_tickets,
        "open_ticket_count": open_ticket_count,
        "total_applications": LoanApplication.objects.filter(customer=customer).count(),
        "docs_needed": LoanApplication.objects.filter(
            customer=customer,
            status=LoanApplication.Status.DOCUMENTS_REQUESTED
        ).count(),
    })


# ══════════════════════════════════════════════════════════════════════════════
# APPLICATIONS
# ══════════════════════════════════════════════════════════════════════════════

def portal_applications(request):
    guard = _login_required_portal(request)
    if guard:
        return guard

    account = _get_portal_account(request)
    applications = LoanApplication.objects.filter(
        customer=account.customer
    ).select_related("product", "preferred_branch").prefetch_related("documents").order_by("-submitted_at")

    return render(request, "portal/applications.html", {
        "account": account,
        "applications": applications,
    })


def portal_application_detail(request, reference):
    guard = _login_required_portal(request)
    if guard:
        return guard

    account = _get_portal_account(request)
    application = get_object_or_404(
        LoanApplication, reference=reference, customer=account.customer
    )
    activities = application.activities.exclude(
        activity_type=ApplicationActivity.ActivityType.NOTE_ADDED  # never show internal notes
    ).order_by("created_at")

    # Document upload
    if request.method == "POST" and request.POST.get("action") == "upload_document":
        from apps.applications.forms import DocumentUploadForm
        from apps.applications.models import ApplicationDocument
        from apps.core.storage import PrivateDocumentStorage
        import os, uuid

        if rate_limit(request, "portal_upload", limit=10, window=60):
            messages.error(request, "Too many uploads. Please wait a moment.")
            return redirect("portal:application_detail", reference=reference)

        upload_form = DocumentUploadForm(request.POST, request.FILES)
        if upload_form.is_valid():
            upload = upload_form.cleaned_data["file"]
            doc = ApplicationDocument(
                application=application,
                document_type=upload_form.cleaned_data["document_type"],
            )
            ext = os.path.splitext(upload.name)[1].lower()
            safe_name = f"{uuid.uuid4().hex}{ext}"
            doc.file.save(safe_name, upload, save=False)
            doc.file_name = upload.name[:300]
            doc.save()
            ApplicationActivity.objects.create(
                application=application,
                activity_type=ApplicationActivity.ActivityType.DOCUMENT_ADDED,
                description=f"Customer uploaded: {doc.document_type}",
            )
            messages.success(request, "Document uploaded successfully.")
        else:
            for errs in upload_form.errors.values():
                for err in errs:
                    messages.error(request, err)
        return redirect("portal:application_detail", reference=reference)

    from apps.applications.forms import DocumentUploadForm
    upload_form = DocumentUploadForm()

    return render(request, "portal/application_detail.html", {
        "account": account,
        "application": application,
        "activities": activities,
        "documents": application.documents.order_by("uploaded_at"),
        "upload_form": upload_form,
    })


# ══════════════════════════════════════════════════════════════════════════════
# SUPPORT TICKETS
# ══════════════════════════════════════════════════════════════════════════════

def portal_tickets(request):
    guard = _login_required_portal(request)
    if guard:
        return guard

    account = _get_portal_account(request)
    tickets = SupportTicket.objects.filter(
        customer=account.customer
    ).order_by("-created_at")

    return render(request, "portal/tickets.html", {
        "account": account,
        "tickets": tickets,
    })


def portal_ticket_submit(request):
    guard = _login_required_portal(request)
    if guard:
        return guard

    account = _get_portal_account(request)

    if request.method == "POST":
        if rate_limit(request, "portal_ticket", limit=5, window=120):
            messages.error(request, "Too many requests. Please wait before submitting again.")
            return redirect("portal:ticket_submit")

        category = request.POST.get("category", "")
        subject = request.POST.get("subject", "").strip()
        description = request.POST.get("description", "").strip()

        if not category or not subject or not description:
            messages.error(request, "Category, subject, and description are required.")
        else:
            ticket = SupportTicket(
                name=account.customer.get_full_name(),
                phone=account.phone,
                email=account.email,
                category=category,
                subject=subject,
                description=description,
                customer=account.customer,
            )
            ticket.reference = generate_reference("KC-TKT", SupportTicket)
            ticket.save()
            SupportMessage.objects.create(
                ticket=ticket,
                is_customer_message=True,
                content=description,
            )
            from apps.support.services import register_ticket_workflows
            register_ticket_workflows(ticket)
            from apps.notifications.services_extra import (
                notify_staff_new_ticket,
                send_ticket_acknowledgement,
            )
            from apps.notifications.sms import send_ticket_sms
            send_ticket_acknowledgement(ticket)
            send_ticket_sms(ticket)
            notify_staff_new_ticket(ticket)
            messages.success(request, f"Support request submitted. Reference: {ticket.reference}")
            return redirect("portal:ticket_detail", reference=ticket.reference)

    categories = SupportTicket.Category.choices
    return render(request, "portal/ticket_submit.html", {
        "account": account,
        "categories": categories,
    })


def portal_ticket_detail(request, reference):
    guard = _login_required_portal(request)
    if guard:
        return guard

    account = _get_portal_account(request)
    ticket = get_object_or_404(SupportTicket, reference=reference, customer=account.customer)

    # Only show non-internal messages to the customer
    public_messages = ticket.messages.filter(is_internal_note=False).order_by("created_at")

    if request.method == "POST":
        reply = request.POST.get("reply", "").strip()
        if reply:
            SupportMessage.objects.create(
                ticket=ticket,
                is_customer_message=True,
                content=reply,
            )
            if ticket.status == SupportTicket.Status.CLOSED:
                ticket.status = SupportTicket.Status.REOPENED
                ticket.save(update_fields=["status", "updated_at"])
            messages.success(request, "Reply sent.")
        return redirect("portal:ticket_detail", reference=reference)

    return render(request, "portal/ticket_detail.html", {
        "account": account,
        "ticket": ticket,
        "messages": public_messages,
    })


# ══════════════════════════════════════════════════════════════════════════════
# PROFILE
# ══════════════════════════════════════════════════════════════════════════════

def portal_profile(request):
    guard = _login_required_portal(request)
    if guard:
        return guard

    account = _get_portal_account(request)
    customer = account.customer

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "change_password":
            current = request.POST.get("current_password", "").strip()
            new_pw = request.POST.get("new_password", "").strip()
            confirm = request.POST.get("confirm_password", "").strip()

            if not account.check_password(current):
                messages.error(request, "Current password is incorrect.")
            elif len(new_pw) < 8:
                messages.error(request, "New password must be at least 8 characters.")
            elif new_pw != confirm:
                messages.error(request, "New passwords do not match.")
            else:
                account.set_password(new_pw)
                account.save()
                messages.success(request, "Password changed successfully.")
        return redirect("portal:profile")

    return render(request, "portal/profile.html", {
        "account": account,
        "customer": customer,
    })

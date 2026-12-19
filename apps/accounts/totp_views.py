"""
accounts/totp_views.py — Two-factor authentication views for staff accounts.

Flow:
  1. Staff member goes to /administration/security/2fa/
  2. If 2FA is not set up: shown a QR code and asked to confirm with their app
  3. After confirming: 2FA is enabled, backup codes are shown once
  4. On subsequent logins: after correct password, redirected to /administration/2fa/verify/
  5. Can disable 2FA from the same screen by entering a valid code
"""

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login

from .totp_service import (
    generate_secret,
    get_provisioning_uri,
    get_qr_code_base64,
    verify_totp,
    generate_backup_codes,
    verify_backup_code,
)

PENDING_2FA_SESSION_KEY = "kc_pending_2fa_user_pk"
PENDING_2FA_NEXT_SESSION_KEY = "kc_pending_2fa_next"


# ── Setup / management ────────────────────────────────────────────────────────

def totp_setup(request):
    """
    GET  — show QR code (generate secret if not already pending)
    POST action=confirm — verify the code and enable 2FA
    POST action=disable — disable 2FA (requires a valid current code)
    POST action=regenerate_backup — issue new backup codes
    """
    if not request.user.is_authenticated or not getattr(request.user, "is_admin_user", False):
        return redirect("administration:login")

    user = request.user

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "confirm":
            secret = request.session.get("pending_totp_secret")
            code = request.POST.get("code", "").strip()
            if not secret:
                messages.error(request, "Session expired. Please start the setup again.")
                return redirect("administration:totp_setup")
            if verify_totp(secret, code):
                backup_codes = generate_backup_codes()
                user.totp_secret = secret
                user.totp_enabled = True
                user.totp_backup_codes = backup_codes
                user.save(update_fields=["totp_secret", "totp_enabled", "totp_backup_codes"])
                request.session.pop("pending_totp_secret", None)
                messages.success(request, "Two-factor authentication enabled.")
                return render(request, "administration/auth/totp_backup_codes.html", {
                    "backup_codes": backup_codes,
                })
            else:
                messages.error(request, "Invalid code. Check your authenticator app and try again.")

        elif action == "disable":
            code = request.POST.get("code", "").strip()
            if verify_totp(user.totp_secret, code) or verify_backup_code(user, code):
                user.totp_enabled = False
                user.totp_secret = ""
                user.totp_backup_codes = []
                user.save(update_fields=["totp_enabled", "totp_secret", "totp_backup_codes"])
                messages.success(request, "Two-factor authentication disabled.")
                return redirect("administration:totp_setup")
            else:
                messages.error(request, "Invalid code.")

        elif action == "regenerate_backup":
            code = request.POST.get("code", "").strip()
            if verify_totp(user.totp_secret, code):
                backup_codes = generate_backup_codes()
                user.totp_backup_codes = backup_codes
                user.save(update_fields=["totp_backup_codes"])
                messages.success(request, "New backup codes generated.")
                return render(request, "administration/auth/totp_backup_codes.html", {
                    "backup_codes": backup_codes,
                    "is_regeneration": True,
                })
            else:
                messages.error(request, "Invalid code.")

    # GET — prepare QR code for setup
    if not user.totp_enabled:
        secret = request.session.get("pending_totp_secret") or generate_secret()
        request.session["pending_totp_secret"] = secret
        uri = get_provisioning_uri(user, secret)
        qr_b64 = get_qr_code_base64(uri)
    else:
        secret = None
        qr_b64 = None

    return render(request, "administration/auth/totp_setup.html", {
        "user": user,
        "totp_enabled": user.totp_enabled,
        "qr_b64": qr_b64,
        "secret": secret,
    })


# ── Login verification ────────────────────────────────────────────────────────

def totp_verify(request):
    """
    Shown after a correct password login when the account has 2FA enabled.
    Verifies the TOTP code or a backup code, then completes the login.
    """
    pending_pk = request.session.get(PENDING_2FA_SESSION_KEY)
    if not pending_pk:
        return redirect("administration:login")

    from .models import User
    try:
        user = User.objects.get(pk=pending_pk)
    except User.DoesNotExist:
        return redirect("administration:login")

    if request.method == "POST":
        code = request.POST.get("code", "").strip()
        if verify_totp(user.totp_secret, code):
            # Complete the login
            request.session.pop(PENDING_2FA_SESSION_KEY, None)
            user.backend = "django.contrib.auth.backends.ModelBackend"
            login(request, user)
            next_url = request.session.pop(PENDING_2FA_NEXT_SESSION_KEY, "administration:dashboard")
            return redirect(next_url)
        elif verify_backup_code(user, code):
            request.session.pop(PENDING_2FA_SESSION_KEY, None)
            user.backend = "django.contrib.auth.backends.ModelBackend"
            login(request, user)
            messages.warning(request, "Backup code used. Please generate new backup codes in your security settings.")
            next_url = request.session.pop(PENDING_2FA_NEXT_SESSION_KEY, "administration:dashboard")
            return redirect(next_url)
        else:
            messages.error(request, "Invalid code. Try again or use a backup code.")

    return render(request, "administration/auth/totp_verify.html", {
        "email": user.email,
    })

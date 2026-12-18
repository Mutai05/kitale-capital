"""
portal/models.py — Customer Portal account model.

A PortalAccount is entirely separate from the staff User model.
Customers log in at /portal/ using their phone number + OTP or
a password they set after verifying their phone.

Phase 7 scope: registration, login, password reset, application
tracking, document upload, support ticket submission.
"""

from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from django.utils import timezone


class PortalAccount(models.Model):
    """An authenticated customer account for the self-service portal."""

    class Status(models.TextChoices):
        PENDING_VERIFICATION = "pending", "Pending Verification"
        ACTIVE = "active", "Active"
        SUSPENDED = "suspended", "Suspended"

    # Link to the CRM customer record
    customer = models.OneToOneField(
        "customers.Customer",
        on_delete=models.CASCADE,
        related_name="portal_account",
    )

    # Authentication — phone is the primary identity
    phone = models.CharField(max_length=20, unique=True, db_index=True)
    email = models.EmailField(blank=True, db_index=True)
    password_hash = models.CharField(max_length=255, blank=True)
    is_verified = models.BooleanField(default=False)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING_VERIFICATION
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Portal Account"
        verbose_name_plural = "Portal Accounts"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Portal: {self.phone} ({self.status})"

    def set_password(self, raw_password: str):
        self.password_hash = make_password(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password(raw_password, self.password_hash)

    @property
    def is_active(self):
        return self.status == self.Status.ACTIVE


class PortalOTP(models.Model):
    """One-time PIN used to verify phone number at registration and login."""

    account = models.ForeignKey(
        PortalAccount, on_delete=models.CASCADE, related_name="otps"
    )
    code = models.CharField(max_length=6)
    purpose = models.CharField(
        max_length=30,
        choices=[
            ("verify_phone", "Phone Verification"),
            ("login", "Login"),
            ("password_reset", "Password Reset"),
        ],
    )
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Portal OTP"
        verbose_name_plural = "Portal OTPs"

    def is_valid(self) -> bool:
        return not self.is_used and self.expires_at > timezone.now()

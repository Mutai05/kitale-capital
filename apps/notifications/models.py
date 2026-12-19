"""notifications/models.py"""

from django.db import models
from django.utils import timezone


class NotificationTemplate(models.Model):
    """Reusable email/SMS template with placeholders."""

    class Channel(models.TextChoices):
        EMAIL = "email", "Email"
        SMS = "sms", "SMS"

    code = models.CharField(max_length=100, unique=True)
    channel = models.CharField(max_length=10, choices=Channel.choices, default=Channel.EMAIL)
    subject = models.CharField(max_length=300)
    body = models.TextField(help_text="Supports {{ placeholders }} rendered by the notification service.")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Notification Template"
        verbose_name_plural = "Notification Templates"
        ordering = ["code"]

    def __str__(self):
        return f"{self.channel} — {self.code}"


class NotificationLog(models.Model):
    """Record of every notification the platform attempts to send."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    template = models.ForeignKey(
        NotificationTemplate, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="logs"
    )
    channel = models.CharField(max_length=10, choices=NotificationTemplate.Channel.choices)
    recipient = models.CharField(max_length=300)
    subject = models.CharField(max_length=300, blank=True)
    body = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    error = models.TextField(blank=True)
    attempt_count = models.PositiveIntegerField(default=0)
    provider_reference = models.CharField(max_length=300, blank=True)
    next_attempt_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Notification Log"
        verbose_name_plural = "Notification Logs"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.channel} → {self.recipient} ({self.status})"

"""audit/models.py"""

from django.db import models
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType


class AuditLog(models.Model):
    class Action(models.TextChoices):
        CREATE = "create", "Created"
        UPDATE = "update", "Updated"
        DELETE = "delete", "Deleted"
        LOGIN = "login", "Logged In"
        LOGOUT = "logout", "Logged Out"
        STATUS_CHANGE = "status_change", "Status Changed"
        DOCUMENT_ACCESS = "document_access", "Document Accessed"
        EXPORT = "export", "Data Exported"
        PERMISSION_CHANGE = "permission_change", "Permission Changed"

    user = models.ForeignKey(
        "accounts.User", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="audit_logs"
    )
    action = models.CharField(max_length=30, choices=Action.choices)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    # Generic relation to any model
    content_type = models.ForeignKey(ContentType, null=True, blank=True, on_delete=models.SET_NULL)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    content_object = GenericForeignKey("content_type", "object_id")

    changes = models.JSONField(null=True, blank=True, help_text="JSON snapshot of changed fields.")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} — {self.get_action_display()} — {self.created_at}"

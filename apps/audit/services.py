"""Audit trail writer for sensitive operations."""

import logging

from .models import AuditLog

logger = logging.getLogger(__name__)


def log_action(*, user, action, description, obj=None, request=None):
    """
    Record an audit entry. Never raises — auditing must not break a request.
    """
    try:
        ip = None
        if request is not None:
            ip = request.META.get("REMOTE_ADDR") or None
        AuditLog.objects.create(
            user=user if (user and user.is_authenticated) else None,
            action=action,
            description=description,
            ip_address=ip,
            content_object=obj,
        )
    except Exception as exc:  # noqa: BLE001
        logger.exception(
            "Audit log write failed",
            extra={
                "audit_action": action,
                "audit_description": description[:500],
                "audit_object": obj.__class__.__name__ if obj is not None else None,
            },
        )

"""
audit/services.py — audit trail writer.

Sensitive operations across the dashboards call log_action so that every
material change is captured in one tamper-evident table.
"""

from .models import AuditLog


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
    except Exception:  # noqa: BLE001
        pass

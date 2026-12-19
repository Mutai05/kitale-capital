from django.test import TestCase
from unittest.mock import patch
from django.contrib.auth import get_user_model
from apps.audit.services import log_action
from apps.audit.models import AuditLog

class AuditFailureVisibilityTests(TestCase):
    def test_audit_write_failure_is_logged_not_silenced(self):
        with patch("apps.audit.services.logger.exception") as logger_exception:
            with patch(
                "apps.audit.services.AuditLog.objects.create",
                side_effect=RuntimeError("database unavailable"),
            ):
                log_action(
                    user=None,
                    action=AuditLog.Action.UPDATE,
                    description="Test audit",
                )
        logger_exception.assert_called_once()

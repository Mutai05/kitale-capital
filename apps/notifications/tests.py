from django.test import TestCase
from django.test import override_settings
from unittest.mock import patch

from apps.notifications.models import NotificationLog
from apps.notifications.sms import send_sms
from django.core.management import call_command
from django.utils import timezone
from datetime import timedelta

class SmsDeliveryTests(TestCase):
    @override_settings(DEBUG=True)
    def test_sms_in_development_is_logged_and_sent(self):
        log = send_sms("+254700000000", "Test message")
        self.assertEqual(log.status, NotificationLog.Status.SENT)
        self.assertEqual(log.attempt_count, 1)

    @override_settings(DEBUG=False)
    def test_sms_failure_is_recorded_without_raising(self):
        with patch(
            "apps.notifications.sms._send_via_gateway",
            side_effect=RuntimeError("gateway unavailable"),
        ):
            log = send_sms("+254700000000", "Test message")
        self.assertEqual(log.status, NotificationLog.Status.FAILED)
        self.assertIn("gateway unavailable", log.error)
        self.assertEqual(log.attempt_count, 1)


class NotificationRetryTests(TestCase):
    @patch("apps.notifications.management.commands.retry_notifications.send_mail")
    def test_failed_email_is_retried_when_due(self, send_mail):
        log = NotificationLog.objects.create(
            channel="email",
            recipient="retry@example.com",
            subject="Retry",
            body="Body",
            status=NotificationLog.Status.FAILED,
            attempt_count=1,
            next_attempt_at=timezone.now() - timedelta(minutes=1),
        )
        call_command("retry_notifications")
        log.refresh_from_db()
        self.assertEqual(log.status, NotificationLog.Status.SENT)
        self.assertEqual(log.attempt_count, 2)
        send_mail.assert_called_once()

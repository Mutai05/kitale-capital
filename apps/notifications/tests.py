from django.test import TestCase
from django.test import override_settings
from unittest.mock import patch

from apps.notifications.models import NotificationLog
from apps.notifications.sms import send_sms
from django.core.management import call_command
from django.utils import timezone
from datetime import timedelta
from apps.applications.models import LoanApplication
from apps.notifications.services import send_email_notification
from apps.notifications.services_extra import (
    _internal_recipients,
    send_application_status_update,
)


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


class NotificationWorkflowTests(TestCase):
    def setUp(self):
        self.application = LoanApplication.objects.create(
            reference="KC-APP-2026-900001",
            first_name="Jane",
            last_name="Customer",
            phone="0700000000",
            email="jane@example.com",
            status=LoanApplication.Status.DOCUMENTS_REQUESTED,
        )

    def test_default_transactional_templates_are_migrated(self):
        from apps.notifications.models import NotificationTemplate

        required_codes = {
            "application_acknowledgement",
            "application_status_update",
            "application_assigned_officer",
            "contact_acknowledgement",
            "internal_new_application",
            "internal_new_enquiry",
            "ticket_acknowledgement",
            "internal_new_ticket",
            "ticket_reply",
            "ticket_assigned_officer",
            "newsletter_broadcast",
        }
        self.assertTrue(
            required_codes.issubset(
                set(NotificationTemplate.objects.values_list("code", flat=True))
            )
        )

    @override_settings(DEBUG=True)
    def test_application_status_changes_are_logged_to_customer(self):
        send_application_status_update(
            self.application,
            previous_status=LoanApplication.Status.CONTACTED,
        )

        email = NotificationLog.objects.get(
            channel="email",
            recipient="jane@example.com",
        )
        sms = NotificationLog.objects.get(
            channel="sms",
            recipient="0700000000",
        )
        self.assertEqual(email.status, NotificationLog.Status.SENT)
        self.assertIn(self.application.reference, email.body)
        self.assertIn("Documents Requested", email.body)
        self.assertEqual(sms.status, NotificationLog.Status.SENT)
        self.assertIn(self.application.reference, sms.body)

    def test_missing_email_template_is_recorded_as_a_failure(self):
        log = send_email_notification(
            "missing_template",
            "jane@example.com",
            {"private": "do not send this dictionary"},
        )

        self.assertEqual(log.status, NotificationLog.Status.FAILED)
        self.assertIn("template", log.error.lower())
        self.assertEqual(log.body, "")
        self.assertIsNone(log.next_attempt_at)

    @override_settings(
        INTERNAL_NOTIFICATION_EMAILS="",
        INTERNAL_NOTIFICATION_EMAIL="",
        DEFAULT_FROM_EMAIL="noreply@example.com",
    )
    def test_blank_internal_recipients_suppress_staff_alerts(self):
        self.assertEqual(_internal_recipients(), [])

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta

from apps.customers.models import Customer
from apps.portal.models import PortalAccount, PortalOTP
from apps.notifications.models import NotificationLog
from apps.support.models import SupportMessage, SupportTicket


class PortalPasswordResetTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            first_name="Reset",
            last_name="Customer",
            phone="0712345678",
            email="reset@example.com",
        )
        self.account = PortalAccount.objects.create(
            customer=self.customer,
            phone=self.customer.phone,
            email=self.customer.email,
            is_verified=True,
            status=PortalAccount.Status.ACTIVE,
        )
        self.account.set_password("OldPassword1!")
        self.account.save()

    def test_reset_requires_and_accepts_one_time_code(self):
        response = self.client.post(
            reverse("portal:password_reset"),
            {"phone": self.customer.phone},
        )
        self.assertRedirects(response, reverse("portal:password_reset_confirm"))

        otp = PortalOTP.objects.get(account=self.account, purpose="password_reset")
        response = self.client.post(
            reverse("portal:password_reset_confirm"),
            {
                "code": otp.code,
                "password": "NewPassword1!",
                "confirm_password": "NewPassword1!",
            },
        )
        self.assertRedirects(response, reverse("portal:login"))

        self.account.refresh_from_db()
        self.assertTrue(self.account.check_password("NewPassword1!"))
        otp.refresh_from_db()
        self.assertTrue(otp.is_used)

        response = self.client.post(
            reverse("portal:password_reset_confirm"),
            {
                "code": otp.code,
                "password": "AnotherPassword1!",
                "confirm_password": "AnotherPassword1!",
            },
        )
        self.assertRedirects(response, reverse("portal:password_reset"), fetch_redirect_response=False)
        self.account.refresh_from_db()
        self.assertFalse(self.account.check_password("AnotherPassword1!"))

    def test_expired_reset_code_is_rejected(self):
        otp = PortalOTP.objects.create(
            account=self.account,
            code="123456",
            purpose="password_reset",
            expires_at=timezone.now() - timedelta(minutes=1),
        )
        session = self.client.session
        session["portal_reset_account"] = self.account.pk
        session["portal_reset_otp"] = otp.pk
        session.save()

        response = self.client.post(
            reverse("portal:password_reset_confirm"),
            {
                "code": "123456",
                "password": "NewPassword1!",
                "confirm_password": "NewPassword1!",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.account.refresh_from_db()
        self.assertTrue(self.account.check_password("OldPassword1!"))


class PortalRegistrationVerificationTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            first_name="Phone",
            last_name="Owner",
            phone="0711111111",
            email="owner@example.com",
        )

    def test_registration_requires_verification_before_login(self):
        response = self.client.post(
            reverse("portal:register"),
            {
                "phone": self.customer.phone,
                "password": "StrongPassword1!",
                "confirm_password": "StrongPassword1!",
            },
        )
        self.assertRedirects(response, reverse("portal:register_verify"))

        account = PortalAccount.objects.get(customer=self.customer)
        self.assertFalse(account.is_verified)
        self.assertEqual(account.status, PortalAccount.Status.PENDING_VERIFICATION)

        otp = PortalOTP.objects.get(account=account, purpose="verify_phone")
        response = self.client.post(
            reverse("portal:register_verify"),
            {"code": otp.code},
        )
        self.assertRedirects(response, reverse("portal:dashboard"))

        account.refresh_from_db()
        otp.refresh_from_db()
        self.assertTrue(account.is_verified)
        self.assertTrue(account.is_active)
        self.assertTrue(otp.is_used)


class PortalSupportWorkflowTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            first_name="Portal",
            last_name="Customer",
            phone="0712222222",
            email="portal@example.com",
        )
        self.account = PortalAccount.objects.create(
            customer=self.customer,
            phone=self.customer.phone,
            email=self.customer.email,
            is_verified=True,
            status=PortalAccount.Status.ACTIVE,
        )
        session = self.client.session
        session["kc_portal_account"] = self.account.pk
        session.save()

    def test_dashboard_uses_compact_mobile_navigation_and_metrics(self):
        response = self.client.get(reverse("portal:dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("portal:applications"))
        self.assertContains(response, reverse("portal:tickets"))
        self.assertContains(response, "mobile-snap-rail--compact")

    def test_customer_ticket_is_linked_and_acknowledged(self):
        response = self.client.post(
            reverse("portal:ticket_submit"),
            {
                "category": SupportTicket.Category.TECHNICAL,
                "subject": "Portal access",
                "description": "I need help with my portal.",
            },
        )

        ticket = SupportTicket.objects.get()
        self.assertRedirects(
            response,
            reverse("portal:ticket_detail", kwargs={"reference": ticket.reference}),
        )
        self.assertEqual(ticket.customer, self.customer)
        self.assertEqual(ticket.phone, self.customer.phone)
        self.assertTrue(
            SupportMessage.objects.filter(
                ticket=ticket,
                is_customer_message=True,
                content="I need help with my portal.",
            ).exists()
        )
        self.assertTrue(
            NotificationLog.objects.filter(
                channel="email",
                recipient=self.customer.email,
                template__code="ticket_acknowledgement",
            ).exists()
        )

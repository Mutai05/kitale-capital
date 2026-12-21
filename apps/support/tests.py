from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta

from apps.accounts.models import User
from apps.applications.models import LoanApplication
from apps.customers.models import Customer
from apps.notifications.models import NotificationLog

from .models import FormalComplaint, SupportMessage, SupportSLA, SupportTicket


class PublicSupportWorkflowTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            first_name="Jane",
            last_name="Customer",
            phone="0700000000",
            email="jane@example.com",
        )
        self.application = LoanApplication.objects.create(
            reference="KC-APP-2026-900002",
            customer=self.customer,
            first_name="Jane",
            last_name="Customer",
            phone=self.customer.phone,
        )
        self.form_data = {
            "name": "Jane Customer",
            "phone": self.customer.phone,
            "email": self.customer.email,
            "category": SupportTicket.Category.APPLICATION_STATUS,
            "subject": "Application progress",
            "description": "Please update me about my application.",
            "related_reference": self.application.reference,
        }

    def test_support_page_links_to_formal_complaint_route(self):
        response = self.client.get(reverse("support:support"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "home-hero-panel")
        self.assertContains(response, 'href="#support-request"')
        self.assertContains(response, reverse("support:complaint"))

    def test_support_request_links_to_matching_application_and_customer(self):
        response = self.client.post(
            reverse("support:support"),
            self.form_data,
        )

        self.assertRedirects(response, reverse("support:success"))
        ticket = SupportTicket.objects.get()
        self.assertEqual(ticket.related_application, self.application)
        self.assertEqual(ticket.customer, self.customer)
        message = SupportMessage.objects.get(ticket=ticket)
        self.assertTrue(message.is_customer_message)
        self.assertEqual(message.content, self.form_data["description"])

    def test_application_reference_requires_matching_phone(self):
        response = self.client.post(
            reverse("support:support"),
            {**self.form_data, "phone": "0712345678"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(SupportTicket.objects.count(), 0)
        self.assertContains(response, "phone number does not match")

    def test_formal_complaint_submission_creates_case_and_follow_up_task(self):
        response = self.client.post(
            reverse("support:complaint"),
            {
                "name": "Jane Customer",
                "phone": self.customer.phone,
                "email": self.customer.email,
                "category": FormalComplaint.Category.APPLICATION,
                "subject": "Application handling",
                "description": "I need a formal review of my enquiry.",
                "related_reference": self.application.reference,
            },
        )

        self.assertRedirects(response, reverse("support:success"))
        ticket = SupportTicket.objects.get(category=SupportTicket.Category.COMPLAINT)
        complaint = FormalComplaint.objects.get(ticket=ticket)
        self.assertEqual(complaint.category, FormalComplaint.Category.APPLICATION)
        self.assertEqual(ticket.related_application, self.application)
        self.assertEqual(ticket.customer, self.customer)
        self.assertTrue(ticket.staff_tasks.exists())

    def test_assigned_investigator_cannot_approve_own_resolution(self):
        investigator = User.objects.create_user(
            email="investigator@example.com",
            password="StrongPassword1!",
            first_name="Case",
            last_name="Investigator",
            role=User.Role.CUSTOMER_SUPPORT,
        )
        reviewer = User.objects.create_user(
            email="reviewer@example.com",
            password="StrongPassword1!",
            first_name="Independent",
            last_name="Reviewer",
            role=User.Role.SYSTEM_ADMIN,
        )
        ticket = SupportTicket.objects.create(
            reference="KC-TKT-2026-910001",
            name="Jane Customer",
            phone="0700000000",
            email="jane@example.com",
            category=SupportTicket.Category.COMPLAINT,
            subject="Complaint review",
            description="A formal complaint.",
        )
        complaint = FormalComplaint.objects.create(
            ticket=ticket,
            status=FormalComplaint.Status.INVESTIGATING,
            investigating_officer=investigator,
        )
        detail_url = reverse("administration:complaints:detail", kwargs={"pk": complaint.pk})
        self.client.force_login(investigator)
        self.client.post(
            detail_url,
            {"action": "resolve", "resolution": "I have completed the review."},
        )
        complaint.refresh_from_db()
        self.assertEqual(complaint.status, FormalComplaint.Status.INVESTIGATING)

        self.client.force_login(reviewer)
        response = self.client.post(
            detail_url,
            {"action": "resolve", "resolution": "Customer record corrected and confirmed."},
        )

        self.assertRedirects(response, detail_url)
        complaint.refresh_from_db()
        ticket.refresh_from_db()
        self.assertEqual(complaint.status, FormalComplaint.Status.RESOLVED)
        self.assertEqual(complaint.resolution_approved_by, reviewer)
        self.assertIsNotNone(complaint.customer_notified_at)
        self.assertEqual(ticket.status, SupportTicket.Status.RESOLVED)
        self.assertTrue(
            NotificationLog.objects.filter(
                template__code="complaint_resolution",
                recipient=ticket.email,
                status=NotificationLog.Status.SENT,
            ).exists()
        )

    def test_escalations_are_recorded_and_sla_targets_are_observed(self):
        investigator = User.objects.create_user(
            email="support-agent@example.com",
            password="StrongPassword1!",
            first_name="Support",
            last_name="Agent",
            role=User.Role.CUSTOMER_SUPPORT,
        )
        ticket = SupportTicket.objects.create(
            reference="KC-TKT-2026-910002",
            name="Jane Customer",
            phone="0700000000",
            category=SupportTicket.Category.COMPLAINT,
            subject="Delayed response",
            description="Please investigate.",
        )
        complaint = FormalComplaint.objects.create(
            ticket=ticket,
            received_at=timezone.now() - timedelta(hours=2),
            status=FormalComplaint.Status.INVESTIGATING,
            investigating_officer=investigator,
            responsible_department="Customer Support",
        )
        SupportSLA.objects.create(
            category=SupportTicket.Category.COMPLAINT,
            priority=SupportTicket.Priority.MEDIUM,
            first_response_minutes=2,
            resolution_hours=24,
            escalation_hours=1,
        )
        self.assertTrue(complaint.first_response_overdue)
        self.assertFalse(complaint.resolution_overdue)
        self.assertTrue(complaint.escalation_overdue)
        self.client.force_login(investigator)

        response = self.client.post(
            reverse("administration:complaints:detail", kwargs={"pk": complaint.pk}),
            {
                "action": "escalate",
                "to_department": "Operations",
                "reason": "Requires cross-team review.",
            },
        )

        self.assertEqual(response.status_code, 302)
        complaint.refresh_from_db()
        ticket.refresh_from_db()
        self.assertEqual(complaint.status, FormalComplaint.Status.ESCALATED)
        self.assertEqual(ticket.status, SupportTicket.Status.ESCALATED)
        self.assertEqual(complaint.escalations.get().to_department, "Operations")
        self.assertFalse(complaint.escalation_overdue)


class PublicSupportFormAccessibilityTests(TestCase):
    def test_complaint_page_has_a_clear_hero_to_form_path(self):
        response = self.client.get(reverse("support:complaint"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "home-hero-panel")
        self.assertContains(response, 'href="#complaint-form"')
        self.assertContains(response, 'id="complaint-form"')

    def test_support_errors_are_summarized_and_associated_with_fields(self):
        response = self.client.post(reverse("support:support"), {})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please correct the following errors")
        self.assertContains(response, 'aria-invalid="true"')
        self.assertContains(response, 'aria-describedby="id_name-error"')
        self.assertContains(response, 'id="id_name-error"')
        self.assertNotContains(response, "novalidate")

    def test_complaint_errors_are_summarized_and_associated_with_fields(self):
        response = self.client.post(reverse("support:complaint"), {})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please correct the following errors")
        self.assertContains(response, 'aria-invalid="true"')
        self.assertContains(response, 'aria-describedby="id_name-error"')
        self.assertContains(response, 'id="id_name-error"')

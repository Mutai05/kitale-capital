from django.test import TestCase
from django.urls import reverse
from django.core.cache import cache

from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.tasks.models import StaffTask

from .models import ContactEnquiry


class ContactEnquiryStaffWorkflowTests(TestCase):
    def setUp(self):
        self.officer = User.objects.create_user(
            email="support@example.com",
            password="StrongPassword1!",
            first_name="Support",
            last_name="Officer",
            role=User.Role.CUSTOMER_SUPPORT,
        )
        self.enquiry = ContactEnquiry.objects.create(
            reference="KC-ENQ-2026-900001",
            full_name="Jane Customer",
            phone="0700000000",
            email="jane@example.com",
            subject="Loan information",
            message="Please call me about available products.",
        )
        self.client.force_login(self.officer)

    def test_staff_can_assign_update_and_add_audited_notes(self):
        detail_url = reverse(
            "administration:enquiries_detail",
            kwargs={"pk": self.enquiry.pk},
        )
        response = self.client.post(
            detail_url,
            {
                "action": "update",
                "status": ContactEnquiry.Status.IN_PROGRESS,
                "assigned_to": self.officer.pk,
            },
        )
        self.assertRedirects(response, detail_url)

        response = self.client.post(
            detail_url,
            {"action": "add_note", "note": "Called; awaiting customer documents."},
        )
        self.assertRedirects(response, detail_url)
        self.enquiry.refresh_from_db()

        self.assertEqual(self.enquiry.status, ContactEnquiry.Status.IN_PROGRESS)
        self.assertEqual(self.enquiry.assigned_to, self.officer)
        self.assertIn("awaiting customer documents", self.enquiry.notes)
        self.assertGreaterEqual(
            AuditLog.objects.filter(object_id=self.enquiry.pk).count(),
            3,
        )

    def test_enquiry_list_links_to_a_full_detail_view(self):
        list_response = self.client.get(reverse("administration:enquiries_list"))
        detail_url = reverse(
            "administration:enquiries_detail",
            kwargs={"pk": self.enquiry.pk},
        )

        self.assertContains(list_response, detail_url)
        self.assertContains(self.client.get(detail_url), self.enquiry.message)

    def test_public_enquiry_creates_a_staff_response_task(self):
        response = self.client.post(
            reverse("contact:contact"),
            {
                "full_name": "Amina Customer",
                "phone": "0700000001",
                "email": "amina@example.com",
                "category": "loan",
                "subject": "Business loan details",
                "message": "Please contact me about business financing.",
                "privacy_acknowledged": "on",
            },
            follow=True,
        )

        self.assertEqual(response.redirect_chain, [(reverse("contact:success"), 302)])
        enquiry = ContactEnquiry.objects.get(email="amina@example.com")
        task = StaffTask.objects.get(enquiry=enquiry)
        self.assertEqual(task.task_type, StaffTask.Type.RESPOND_ENQUIRY)
        self.assertIsNone(task.customer)
        self.assertContains(response, enquiry.reference)
        self.assertContains(response, "follow up using the contact details")


class PublicContactFormAccessibilityTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_contact_form_uses_native_validation_and_mobile_autofill(self):
        response = self.client.get(reverse("contact:contact"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "home-hero-panel")
        self.assertNotContains(response, "novalidate")
        self.assertContains(response, 'type="tel"')
        self.assertContains(response, 'autocomplete="name"')
        self.assertContains(response, 'autocomplete="email"')
        self.assertContains(response, "(required)")

    def test_contact_details_card_is_hidden_when_site_details_are_empty(self):
        response = self.client.get(reverse("contact:contact"))

        self.assertNotContains(response, "Get in Touch")
        self.assertContains(response, "Looking to apply?")

    def test_invalid_branch_query_does_not_break_contact_page(self):
        response = self.client.get(
            reverse("contact:contact"),
            {"branch": "not-a-branch"},
        )

        self.assertEqual(response.status_code, 200)

    def test_server_validation_errors_are_announced_and_linked_to_fields(self):
        response = self.client.post(
            reverse("contact:contact"),
            {
                "full_name": "Amina Customer",
                "phone": "",
                "email": "not-an-email",
                "category": "",
                "subject": "",
                "message": "",
                "preferred_branch": "not-a-branch",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aria-describedby="phone-error"')
        self.assertContains(response, 'aria-describedby="email-error"')
        self.assertContains(response, 'aria-describedby="category-error"')
        self.assertContains(response, 'aria-describedby="preferred-branch-error"')
        self.assertContains(response, 'id="privacy-acknowledged-error"')
        self.assertContains(response, 'role="alert"')
        self.assertContains(response, 'value="Amina Customer"')

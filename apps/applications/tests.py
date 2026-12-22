"""
Application workflow tests — permitted transitions, decision gating,
and document upload validation.
"""

from django.test import TestCase

from .workflow import can_transition, DECISION_STATUSES
from .forms import ApplicationStep1Form, ApplicationStep2Form, DocumentUploadForm
from .models import LoanApplication
from apps.accounts.models import User
from django.urls import reverse
from apps.products.models import Product, ProductCategory
from apps.branches.models import Branch
from apps.customers.models import Customer


class TransitionTableTests(TestCase):
    def test_permitted_paths(self):
        self.assertTrue(can_transition("new", "contact_pending"))
        self.assertTrue(can_transition("contacted", "documents_requested"))
        self.assertTrue(can_transition("under_review", "assessment"))
        self.assertTrue(can_transition("assessment", "approved"))
        self.assertTrue(can_transition("approved", "closed"))

    def test_forbidden_paths(self):
        # A new application can never jump straight to a decision
        self.assertFalse(can_transition("new", "approved"))
        self.assertFalse(can_transition("new", "declined"))
        # Nor can a contacted application leap to approval
        self.assertFalse(can_transition("contacted", "approved"))
        # Closed is terminal
        self.assertFalse(can_transition("closed", "new"))
        self.assertFalse(can_transition("closed", "under_review"))

    def test_decision_statuses_are_terminal_gates(self):
        self.assertEqual(
            DECISION_STATUSES,
            {LoanApplication.Status.APPROVED, LoanApplication.Status.DECLINED},
        )


class DecisionRoleTests(TestCase):
    def test_officer_role_cannot_decide(self):
        from apps.accounts.permissions import can_decide_applications
        officer = User(role=User.Role.APPLICATION_OFFICER)
        self.assertFalse(can_decide_applications(officer))

    def test_marketing_role_cannot_decide(self):
        from apps.accounts.permissions import can_decide_applications
        marketer = User(role=User.Role.MARKETING_MANAGER)
        self.assertFalse(can_decide_applications(marketer))

    def test_super_admin_can_decide(self):
        from apps.accounts.permissions import can_decide_applications
        admin = User(role=User.Role.SUPER_ADMIN)
        self.assertTrue(can_decide_applications(admin))


class FakeFile:
    """Minimal upload stand-in for form validation tests."""

    def __init__(self, name: str, content: bytes, size: int):
        self.name = name
        self.content = content
        self.size = size
        self._pos = 0

    def read(self, n=-1):
        chunk = self.content[self._pos:self._pos + max(n, 0)] if n and n > 0 else self.content[self._pos:]
        self._pos += len(chunk)
        return chunk

    def seek(self, pos):
        self._pos = pos


class DocumentUploadFormTests(TestCase):
    def test_accepts_valid_pdf(self):
        upload = FakeFile("payslip.pdf", b"%PDF-1.4 rest", 20)
        form = DocumentUploadForm(data={"document_type": "Payslip"}, files={"file": upload})
        self.assertTrue(form.is_valid(), form.errors)

    def test_rejects_disallowed_extension(self):
        upload = FakeFile("script.exe", b"%PDF-1.4", 8)
        form = DocumentUploadForm(data={"document_type": "Other"}, files={"file": upload})
        self.assertFalse(form.is_valid())

    def test_rejects_extension_content_mismatch(self):
        upload = FakeFile("fake.pdf", b"not-a-pdf", 10)
        form = DocumentUploadForm(data={"document_type": "Other"}, files={"file": upload})
        self.assertFalse(form.is_valid())

class ApplicationFormAccessibilityTests(TestCase):
    def test_application_step_form_associates_errors_with_fields(self):
        form = ApplicationStep2Form(data={})

        self.assertFalse(form.is_valid())
        self.assertEqual(form["first_name"].field.widget.attrs["aria-invalid"], "true")
        self.assertEqual(
            form["first_name"].field.widget.attrs["aria-describedby"],
            "id_first_name-error",
        )


class ApplicationTermUnitTests(TestCase):
    def test_application_shows_and_validates_selected_product_unit(self):
        category = ProductCategory.objects.create(name="Short Term")
        product = Product.objects.create(
            name="Weekly Loan",
            code="WEEKLY-APP",
            category=category,
            short_description="Short-term finance.",
            description="Short-term finance details.",
            minimum_amount=1000,
            maximum_amount=10000,
            minimum_term=1,
            maximum_term=8,
            term_unit=Product.TermUnit.WEEKS,
            status=Product.Status.PUBLISHED,
        )

        initial_form = ApplicationStep1Form(initial={"product": product.pk})
        self.assertIn(
            "Weekly Loan — KES 1,000.00–KES 10,000.00 · 1-8 weeks",
            [label for _, label in initial_form.fields["product"].choices],
        )
        self.assertIn(
            "within the selected product's displayed KES range",
            initial_form.fields["requested_amount"].help_text,
        )
        self.assertEqual(
            initial_form.fields["repayment_period"].label,
            "Repayment period (weeks)",
        )

        form = ApplicationStep1Form(data={
            "product": product.pk,
            "requested_amount": "1000",
            "repayment_period": "9",
        })

        self.assertFalse(form.is_valid())
        self.assertIn("Maximum term is 8 weeks.", form.errors["repayment_period"])


class ApplicationSubmissionSafetyTests(TestCase):
    def setUp(self):
        category = ProductCategory.objects.create(name="Personal")
        self.product = Product.objects.create(
            name="Test Loan",
            code="TEST-LOAN",
            category=category,
            short_description="Test",
            description="Test",
            minimum_amount=1000,
            maximum_amount=100000,
            minimum_term=1,
            maximum_term=24,
            status=Product.Status.PUBLISHED,
        )
        self.branch = Branch.objects.create(
            name="Kitale",
            code="KIT",
            slug="kitale",
            county="Trans Nzoia",
            town="Kitale",
            physical_address="Kitale town",
            is_active=True,
        )

    def test_duplicate_submission_token_returns_existing_application(self):
        session = self.client.session
        session["kc_application_data"] = {
            "step1": {
                "product_id": self.product.pk,
                "requested_amount": "10000",
                "repayment_period": 12,
                "preferred_branch_id": self.branch.pk,
            },
            "step2": {
                "first_name": "Jane",
                "last_name": "Doe",
                "phone": "0700000000",
                "email": "",
            },
            "step3": {"customer_type": "salaried", "employer": "Employer"},
            "step5": {
                "privacy_acknowledged": True,
                "contact_consent": True,
                "accuracy_declaration": True,
            },
            "submission_token": "duplicate-token",
        }
        session.save()

        existing = LoanApplication.objects.create(
            reference="KC-APP-TEST",
            submission_token="duplicate-token",
            first_name="Jane",
            last_name="Doe",
            phone="0700000000",
            product=self.product,
        )

        response = self.client.post(
            reverse("applications:review"),
            {"submission_token": "duplicate-token"},
        )
        self.assertRedirects(
            response,
            reverse("applications:confirmation", kwargs={"reference": existing.reference}),
        )
        self.assertEqual(LoanApplication.objects.count(), 1)

    def test_stale_unpublished_product_cannot_be_submitted(self):
        self.product.status = Product.Status.SUSPENDED
        self.product.save(update_fields=["status"])
        session = self.client.session
        session["kc_application_data"] = {
            "step1": {"product_id": self.product.pk, "requested_amount": "10000", "repayment_period": 12},
            "step2": {"first_name": "Jane", "last_name": "Doe", "phone": "0700000000"},
            "step3": {"customer_type": "salaried"},
            "step5": {"privacy_acknowledged": True, "contact_consent": True, "accuracy_declaration": True},
        }
        session.save()

        response = self.client.post(reverse("applications:review"), {"submission_token": "stale-token"})
        self.assertRedirects(response, reverse("applications:start"))

    def test_application_wizard_progress_includes_review_as_step_six(self):
        response = self.client.get(reverse("applications:start"))
        self.assertContains(response, "Step 1 of 6")

        session = self.client.session
        session["kc_application_data"] = {
            "step1": {
                "product_id": self.product.pk,
                "requested_amount": "10000",
                "repayment_period": 12,
            },
            "step2": {"first_name": "Jane", "last_name": "Doe", "phone": "0700000000"},
            "step3": {"customer_type": "salaried"},
            "step5": {
                "privacy_acknowledged": True,
                "contact_consent": True,
                "accuracy_declaration": True,
            },
        }
        session["kc_wizard_docs"] = [
            {
                "document_type": "Payslip",
                "file_name": "recent-payslip.pdf",
                "stored_path": "wizard/preview.pdf",
            }
        ]
        session.save()

        response = self.client.get(reverse("applications:review"))
        self.assertContains(response, "Step 6 of 6")
        self.assertContains(response, "Review")
        self.assertContains(response, "recent-payslip.pdf")
        self.assertContains(response, self.product.get_term_unit_display().lower())
        self.assertContains(response, "Marketing updates")

    def test_business_application_uses_supported_customer_types(self):
        session = self.client.session
        session["kc_application_data"] = {
            "step1": {
                "product_id": self.product.pk,
                "requested_amount": "10000",
                "repayment_period": 12,
            },
            "step2": {
                "first_name": "Amina",
                "last_name": "Njeri",
                "phone": "0700000000",
                "email": "",
                "county": "Trans Nzoia",
                "town": "Kitale",
            },
            "step3": {
                "customer_type": "business",
                "business_name": "Amina Stores",
                "business_type": "Retail",
                "business_location": "Kitale",
                "years_in_operation": "3 years",
                "estimated_revenue": "80000",
            },
            "step5": {
                "privacy_acknowledged": True,
                "contact_consent": True,
                "accuracy_declaration": True,
            },
            "submission_token": "business-application-token",
        }
        session.save()

        response = self.client.post(
            reverse("applications:review"),
            {"submission_token": "business-application-token"},
        )

        application = LoanApplication.objects.get(reference__startswith="KC-APP-")
        customer = Customer.objects.get(phone="0700000000")
        self.assertRedirects(
            response,
            reverse("applications:confirmation", kwargs={"reference": application.reference}),
        )
        self.assertEqual(application.customer_type, LoanApplication.CustomerType.BUSINESS_OWNER)
        self.assertEqual(customer.customer_type, Customer.CustomerType.BUSINESS_OWNER)
        self.assertEqual(customer.business_name, "Amina Stores")
        self.assertEqual(customer.business_type, "Retail")

    def test_customer_can_complete_the_business_application_wizard(self):
        response = self.client.post(
            reverse("applications:start"),
            {
                "product": self.product.pk,
                "requested_amount": "12000",
                "repayment_period": "12",
                "preferred_branch": self.branch.pk,
            },
        )
        self.assertRedirects(response, reverse("applications:step2"))

        response = self.client.post(
            reverse("applications:step2"),
            {
                "first_name": "Amina",
                "last_name": "Njeri",
                "phone": "0700000000",
                "email": "amina@example.com",
                "county": "Trans Nzoia",
                "town": "Kitale",
                "address": "",
            },
        )
        self.assertRedirects(response, reverse("applications:step3"))

        response = self.client.post(
            reverse("applications:step3"),
            {
                "customer_type": "business",
                "business_name": "Amina Stores",
                "business_type": "Retail",
                "business_location": "Kitale",
                "years_in_operation": "3 years",
                "estimated_revenue": "80000",
            },
        )
        self.assertRedirects(response, reverse("applications:step4"))
        self.assertEqual(
            self.client.session["kc_application_data"]["step3"]["estimated_revenue"],
            "80000",
        )

        self.assertEqual(self.client.get(reverse("applications:step4")).status_code, 200)
        response = self.client.post(
            reverse("applications:step5"),
            {
                "privacy_acknowledged": "on",
                "contact_consent": "on",
                "accuracy_declaration": "on",
            },
        )
        self.assertRedirects(response, reverse("applications:review"))
        self.assertEqual(self.client.get(reverse("applications:review")).status_code, 200)
        submission_token = self.client.session["kc_application_data"]["submission_token"]

        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(
                reverse("applications:review"),
                {"submission_token": submission_token},
            )
        application = LoanApplication.objects.get(phone="0700000000")
        self.assertRedirects(
            response,
            reverse(
                "applications:confirmation",
                kwargs={"reference": application.reference},
            ),
        )
        self.assertEqual(application.customer_type, LoanApplication.CustomerType.BUSINESS_OWNER)
        self.assertEqual(application.estimated_revenue, 80000)
        self.assertEqual(application.preferred_branch, self.branch)
        self.assertTrue(application.staff_tasks.filter(task_type="review_application").exists())

    def test_calculator_handoff_is_not_attached_to_changed_amount(self):
        from apps.calculators.models import CalculationRecord

        calculation = CalculationRecord.objects.create(
            product=self.product,
            product_name=self.product.name,
            interest_type="flat",
            interest_rate="10",
            principal="10000",
            num_instalments=12,
            periodic_instalment="1000",
            total_interest="2000",
            total_repayment="12000",
        )
        self.client.get(
            reverse("applications:start"),
            {"calc": calculation.reference},
        )

        response = self.client.post(
            reverse("applications:start"),
            {
                "product": self.product.pk,
                "requested_amount": "20000",
                "repayment_period": "12",
            },
        )

        self.assertRedirects(response, reverse("applications:step2"))
        step1 = self.client.session["kc_application_data"]["step1"]
        self.assertEqual(step1["estimated_instalment"], "")
        self.assertEqual(step1["calculation_reference"], "")

    def test_confirmation_page_requires_the_submitting_session(self):
        from django.test import Client

        application = LoanApplication.objects.create(
            reference="KC-APP-2026-000001",
            first_name="Private",
            last_name="Applicant",
            phone="0700000000",
        )

        outsider_response = Client().get(
            reverse(
                "applications:confirmation",
                kwargs={"reference": application.reference},
            )
        )
        self.assertEqual(outsider_response.status_code, 404)


class ApplicationStaffWorkflowTests(TestCase):
    def setUp(self):
        from apps.accounts.models import User

        self.officer = User.objects.create_user(
            email="officer@example.com",
            password="StrongPassword1!",
            first_name="Amina",
            last_name="Officer",
            role=User.Role.APPLICATION_OFFICER,
        )
        self.assignee = User.objects.create_user(
            email="assignee@example.com",
            password="StrongPassword1!",
            first_name="John",
            last_name="Assignee",
            role=User.Role.APPLICATION_OFFICER,
        )
        self.application = LoanApplication.objects.create(
            reference="KC-APP-2026-900003",
            first_name="Jane",
            last_name="Customer",
            phone="0700000000",
            email="jane@example.com",
        )
        self.client.force_login(self.officer)

    def test_status_change_and_assignment_notify_the_right_recipients(self):
        from apps.notifications.models import NotificationLog

        self.application.assigned_officer = self.officer
        self.application.save(update_fields=["assigned_officer"])
        detail_url = reverse(
            "administration:applications_detail",
            kwargs={"pk": self.application.pk},
        )
        response = self.client.post(
            detail_url,
            {"action": "update_status", "status": LoanApplication.Status.CONTACT_PENDING},
        )
        self.assertRedirects(response, detail_url)
        self.application.refresh_from_db()
        self.assertEqual(
            self.application.status,
            LoanApplication.Status.CONTACT_PENDING,
        )
        status_email = NotificationLog.objects.get(
            channel="email",
            recipient="jane@example.com",
        )
        self.assertIn(self.application.reference, status_email.body)

        response = self.client.post(
            detail_url,
            {"action": "assign", "officer_id": self.assignee.pk},
        )
        self.assertRedirects(response, reverse("administration:applications_list"))
        self.application.refresh_from_db()
        self.assertEqual(self.application.assigned_officer, self.assignee)
        assignment_email = NotificationLog.objects.get(
            channel="email",
            recipient=self.assignee.email,
        )
        self.assertIn(self.application.reference, assignment_email.body)

    def test_assignment_rejects_users_without_operational_roles(self):
        from apps.accounts.models import User

        ineligible = User.objects.create_user(
            email="editor@example.com",
            password="StrongPassword1!",
            first_name="Content",
            last_name="Editor",
            role=User.Role.CONTENT_EDITOR,
        )
        self.client.post(
            reverse(
                "administration:applications_detail",
                kwargs={"pk": self.application.pk},
            ),
            {"action": "assign", "officer_id": ineligible.pk},
        )
        self.application.refresh_from_db()
        self.assertIsNone(self.application.assigned_officer)

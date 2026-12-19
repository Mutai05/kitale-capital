"""
Application workflow tests — permitted transitions, decision gating,
and document upload validation.
"""

from django.test import TestCase

from .workflow import can_transition, DECISION_STATUSES
from .forms import DocumentUploadForm
from .models import LoanApplication
from apps.accounts.models import User
from django.urls import reverse
from apps.products.models import Product, ProductCategory
from apps.branches.models import Branch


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
        session.save()

        response = self.client.get(reverse("applications:review"))
        self.assertContains(response, "Step 6 of 6")
        self.assertContains(response, "Review")

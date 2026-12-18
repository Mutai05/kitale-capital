"""
Application workflow tests — permitted transitions, decision gating,
and document upload validation.
"""

from django.test import TestCase

from .workflow import can_transition, DECISION_STATUSES
from .forms import DocumentUploadForm
from .models import LoanApplication
from apps.accounts.models import User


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

from django.test import TestCase
from django.urls import reverse
from django.test import override_settings
import os
import tempfile

from apps.accounts.models import User
from apps.applications.models import LoanApplication, ApplicationDocument
from apps.branches.models import Branch
from apps.customers.models import Customer


class PrivateDocumentDownloadTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="officer@example.com",
            password="StrongPassword1!",
            first_name="Test",
            last_name="Officer",
            role=User.Role.APPLICATION_OFFICER,
            is_staff=True,
        )
        self.customer = Customer.objects.create(
            first_name="Private",
            last_name="Document",
            phone="0700000001",
        )
        self.branch = Branch.objects.create(
            name="Test Branch",
            code="TEST",
            county="Trans Nzoia",
            town="Kitale",
            physical_address="Test",
        )
        self.application = LoanApplication.objects.create(
            reference="KC-APP-PRIVATE",
            customer=self.customer,
            preferred_branch=self.branch,
            first_name="Private",
            last_name="Document",
            phone="0700000001",
        )
        self.document = ApplicationDocument.objects.create(
            application=self.application,
            document_type="National ID",
            file="application_documents/test.txt",
            file_name="../../identity.txt",
        )
        self.client.force_login(self.user)

    @override_settings(PRIVATE_STORAGE_ROOT="/does/not/exist")
    def test_missing_private_document_returns_not_found(self):
        response = self.client.get(
            reverse("administration:document_download", kwargs={"pk": self.document.pk})
        )
        self.assertEqual(response.status_code, 404)

    def test_private_document_response_has_no_store_headers(self):
        with tempfile.TemporaryDirectory() as private_root:
            os.makedirs(os.path.join(private_root, "application_documents"))
            path = os.path.join(private_root, "application_documents", "test.txt")
            with open(path, "wb") as handle:
                handle.write(b"private")

            with self.settings(PRIVATE_STORAGE_ROOT=private_root):
                response = self.client.get(
                    reverse("administration:document_download", kwargs={"pk": self.document.pk})
                )

            self.assertEqual(response.status_code, 200)
            self.assertEqual(
                response["Content-Disposition"],
                'attachment; filename="identity.txt"',
            )
            self.assertIn("no-store", response["Cache-Control"])
            self.assertEqual(response["X-Content-Type-Options"], "nosniff")

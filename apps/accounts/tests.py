from django.test import TestCase
from django.urls import reverse
from django.test import override_settings
import os
import tempfile

from apps.accounts.models import User
from apps.applications.models import LoanApplication, ApplicationDocument
from apps.branches.models import Branch
from apps.customers.models import Customer
from apps.support.models import SupportTicket


class AdministrationLogoutTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(
            email="admin-logout@example.com",
            password="StrongPassword1!",
            first_name="Admin",
            last_name="User",
            role=User.Role.SUPER_ADMIN,
            is_staff=True,
        )
        self.client.force_login(user)

    def test_logout_requires_post(self):
        logout_url = reverse("administration:logout")

        self.assertEqual(self.client.get(logout_url).status_code, 405)
        response = self.client.post(logout_url)

        self.assertRedirects(response, reverse("administration:login"))
        self.assertNotIn("_auth_user_id", self.client.session)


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
            assigned_officer=self.user,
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


class BranchManagerScopeTests(TestCase):
    def setUp(self):
        self.branch = Branch.objects.create(
            name="Kitale Branch",
            code="KTL",
            county="Trans Nzoia",
            town="Kitale",
            physical_address="Main Street",
        )
        self.other_branch = Branch.objects.create(
            name="Eldoret Branch",
            code="ELD",
            county="Uasin Gishu",
            town="Eldoret",
            physical_address="Market Road",
        )
        self.manager = User.objects.create_user(
            email="manager@example.com",
            password="StrongPassword1!",
            first_name="Branch",
            last_name="Manager",
            role=User.Role.BRANCH_MANAGER,
            branch=self.branch,
        )
        self.local_customer = Customer.objects.create(
            customer_number="KC-CUST-BM-LOCAL",
            first_name="Local",
            last_name="Customer",
            phone="0700000011",
            preferred_branch=self.branch,
        )
        self.other_customer = Customer.objects.create(
            customer_number="KC-CUST-BM-OTHER",
            first_name="Other",
            last_name="Customer",
            phone="0700000012",
            preferred_branch=self.other_branch,
        )
        self.local_application = LoanApplication.objects.create(
            reference="KC-APP-LOCAL",
            submission_token="branch-local-application",
            customer=self.local_customer,
            preferred_branch=self.branch,
            first_name="Local",
            last_name="Customer",
            phone="0700000011",
        )
        self.other_application = LoanApplication.objects.create(
            reference="KC-APP-OTHER",
            submission_token="branch-other-application",
            customer=self.other_customer,
            preferred_branch=self.other_branch,
            first_name="Other",
            last_name="Customer",
            phone="0700000012",
        )
        self.local_ticket = SupportTicket.objects.create(
            reference="KC-TKT-BM-LOCAL",
            name="Local Customer",
            phone="0700000011",
            category=SupportTicket.Category.OTHER,
            subject="Local request",
            description="Local support request",
            branch=self.branch,
        )
        self.other_ticket = SupportTicket.objects.create(
            reference="KC-TKT-BM-OTHER",
            name="Other Customer",
            phone="0700000012",
            category=SupportTicket.Category.OTHER,
            subject="Other request",
            description="Other support request",
            branch=self.other_branch,
        )
        self.unassigned_ticket = SupportTicket.objects.create(
            reference="KC-TKT-BM-UNASSIGNED",
            name="Unassigned Customer",
            phone="0700000013",
            category=SupportTicket.Category.OTHER,
            subject="Unassigned request",
            description="Unassigned support request",
        )
        self.client.force_login(self.manager)

    def test_staff_lists_and_dashboard_are_limited_to_assigned_branch(self):
        applications = self.client.get(reverse("administration:applications_list"))
        customers = self.client.get(reverse("administration:customers_list"))
        tickets = self.client.get(reverse("administration:support_list"))
        dashboard = self.client.get(reverse("administration:dashboard"))

        self.assertEqual(
            [application.pk for application in applications.context["applications"]],
            [self.local_application.pk],
        )
        self.assertEqual(
            [customer.pk for customer in customers.context["customers"]],
            [self.local_customer.pk],
        )
        self.assertEqual(
            [ticket.pk for ticket in tickets.context["tickets"]],
            [self.local_ticket.pk],
        )
        self.assertEqual(dashboard.context["total_customers"], 1)
        self.assertEqual(
            [app.pk for app in dashboard.context["recent_applications"]],
            [self.local_application.pk],
        )

    def test_staff_cannot_open_another_branch_customer_or_application(self):
        customer_response = self.client.get(
            reverse("administration:customers_detail", kwargs={"pk": self.other_customer.pk})
        )
        application_response = self.client.get(
            reverse("administration:applications_detail", kwargs={"pk": self.other_application.pk})
        )

        self.assertEqual(customer_response.status_code, 404)
        self.assertEqual(application_response.status_code, 404)

    def test_branch_manager_without_branch_fails_closed(self):
        self.manager.branch = None
        self.manager.save(update_fields=["branch"])
        applications = self.client.get(reverse("administration:applications_list"))
        customers = self.client.get(reverse("administration:customers_list"))
        tickets = self.client.get(reverse("administration:support_list"))
        dashboard = self.client.get(reverse("administration:dashboard"))

        self.assertEqual(applications.context["total"], 0)
        self.assertEqual(customers.context["total"], 0)
        self.assertEqual(len(tickets.context["tickets"]), 0)
        self.assertEqual(dashboard.context["total_customers"], 0)
        self.assertEqual(dashboard.context["daily_trend_total"], 0)

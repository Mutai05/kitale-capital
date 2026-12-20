from datetime import datetime, time, timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.applications.models import LoanApplication
from apps.branches.models import Branch
from apps.customers.models import Customer
from apps.reports.views import _csv_safe
from apps.support.models import SupportTicket


class ReportAccessAndFilteringTests(TestCase):
    def setUp(self):
        self.branch = Branch.objects.create(
            name="Kitale Branch",
            code="RPT-KTL",
            county="Trans Nzoia",
            town="Kitale",
            physical_address="Main Street",
        )
        self.other_branch = Branch.objects.create(
            name="Eldoret Branch",
            code="RPT-ELD",
            county="Uasin Gishu",
            town="Eldoret",
            physical_address="Market Road",
        )
        self.manager = User.objects.create_user(
            email="report-branch@example.com",
            password="StrongPassword1!",
            first_name="Branch",
            last_name="Manager",
            role=User.Role.BRANCH_MANAGER,
            branch=self.branch,
        )
        self.local_customer = Customer.objects.create(
            customer_number="KC-CUST-RPT-LOCAL",
            first_name="Local",
            last_name="Customer",
            phone="0710000001",
            preferred_branch=self.branch,
        )
        self.remote_customer = Customer.objects.create(
            customer_number="KC-CUST-RPT-REMOTE",
            first_name="Remote",
            last_name="Customer",
            phone="0710000002",
            preferred_branch=self.other_branch,
        )
        self.local_application = LoanApplication.objects.create(
            reference="KC-REPORT-LOCAL",
            submission_token="report-local-application",
            customer=self.local_customer,
            preferred_branch=self.branch,
            first_name="=1+1",
            last_name="Local",
            phone="0710000001",
        )
        self.remote_application = LoanApplication.objects.create(
            reference="KC-REPORT-REMOTE",
            submission_token="report-remote-application",
            customer=self.remote_customer,
            preferred_branch=self.other_branch,
            first_name="Remote",
            last_name="Customer",
            phone="0710000002",
        )
        self.local_ticket = SupportTicket.objects.create(
            reference="KC-TKT-REPORT-LOCAL",
            name="Local Customer",
            phone="0710000001",
            category=SupportTicket.Category.OTHER,
            subject="Local request",
            description="Local support request",
            branch=self.branch,
        )
        self.remote_ticket = SupportTicket.objects.create(
            reference="KC-TKT-REPORT-REMOTE",
            name="Remote Customer",
            phone="0710000002",
            category=SupportTicket.Category.OTHER,
            subject="Remote request",
            description="Remote support request",
            branch=self.other_branch,
        )

    def test_branch_manager_report_is_branch_scoped_and_honors_both_dates(self):
        today = timezone.localdate()
        yesterday = today - timedelta(days=1)
        outside_range = timezone.make_aware(
            datetime.combine(today, time(hour=12)),
            timezone.get_current_timezone(),
        )
        inside_range = timezone.make_aware(
            datetime.combine(yesterday, time(hour=12)),
            timezone.get_current_timezone(),
        )
        Customer.objects.filter(pk=self.local_customer.pk).update(created_at=inside_range)
        Customer.objects.filter(pk=self.remote_customer.pk).update(created_at=inside_range)
        SupportTicket.objects.filter(pk=self.local_ticket.pk).update(created_at=inside_range)
        SupportTicket.objects.filter(pk=self.remote_ticket.pk).update(created_at=inside_range)
        LoanApplication.objects.filter(pk=self.local_application.pk).update(submitted_at=inside_range)
        LoanApplication.objects.filter(pk=self.remote_application.pk).update(submitted_at=inside_range)
        Customer.objects.create(
            customer_number="KC-CUST-RPT-LATE",
            first_name="Too Late",
            last_name="Customer",
            phone="0710000003",
            preferred_branch=self.branch,
        )
        late_customer = Customer.objects.get(phone="0710000003")
        Customer.objects.filter(pk=late_customer.pk).update(created_at=outside_range)

        self.client.force_login(self.manager)
        response = self.client.get(
            reverse("reports_overview"),
            {"since": yesterday.isoformat(), "until": yesterday.isoformat()},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_customers"], 1)
        self.assertEqual(response.context["total_tickets"], 1)
        self.assertEqual(response.context["total_applications"], 1)

    def test_branch_manager_without_branch_gets_no_report_data(self):
        self.manager.branch = None
        self.manager.save(update_fields=["branch"])
        self.client.force_login(self.manager)

        response = self.client.get(reverse("reports_overview"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_applications"], 0)
        self.assertEqual(response.context["total_customers"], 0)
        self.assertEqual(response.context["total_tickets"], 0)

    def test_roles_without_reporting_access_are_denied(self):
        marketing = User.objects.create_user(
            email="marketing@example.com",
            password="StrongPassword1!",
            first_name="Marketing",
            last_name="Manager",
            role=User.Role.MARKETING_MANAGER,
        )
        self.client.force_login(marketing)

        response = self.client.get(reverse("reports_overview"))

        self.assertEqual(response.status_code, 403)

    def test_branch_managers_cannot_export_identifiable_reports(self):
        self.client.force_login(self.manager)

        response = self.client.get(
            reverse("reports_applications"),
            {"export": "1"},
        )

        self.assertEqual(response.status_code, 403)

    def test_csv_formula_prefix_is_neutralized(self):
        self.assertEqual(_csv_safe("=1+1"), "'=1+1")
        self.assertEqual(_csv_safe("ordinary text"), "ordinary text")

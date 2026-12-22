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
from apps.products.models import Product, ProductCategory, ProductFee, ProductRequirement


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
        self.assertContains(dashboard, 'aria-label="Primary navigation"')
        self.assertContains(dashboard, "mobile-snap-rail--compact")
        self.assertContains(dashboard, self.local_application.phone, count=2)
        self.assertContains(
            dashboard,
            f'<span class="text-right">{self.branch.town}</span>',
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

class ProductCatalogCrudTests(TestCase):
    def setUp(self):
        self.manager = User.objects.create_user(
            email="product-manager@example.com",
            password="StrongPassword1!",
            first_name="Product",
            last_name="Manager",
            role=User.Role.PRODUCT_MANAGER,
        )
        self.client.force_login(self.manager)
        self.category = ProductCategory.objects.create(name="Business")
        self.product = Product.objects.create(
            name="Business finance",
            code="BUS-CRUD",
            category=self.category,
            short_description="Business finance information.",
            description="Review the available information.",
        )
        self.product_url = reverse(
            "administration:products_edit",
            kwargs={"pk": self.product.pk},
        )

    def test_fee_and_requirement_records_can_be_updated_and_removed(self):
        create_fee_response = self.client.post(
            self.product_url,
            {
                "action": "add_fee",
                "name": "Initial fee",
                "fee_type": ProductFee.FeeType.FIXED,
                "amount": "40.00",
                "is_upfront": "on",
                "is_active": "on",
            },
        )
        create_requirement_response = self.client.post(
            self.product_url,
            {
                "action": "add_requirement",
                "requirement_type": ProductRequirement.RequirementType.DOCUMENT,
                "description": "Business records",
                "is_mandatory": "on",
                "display_order": "0",
            },
        )
        self.assertRedirects(create_fee_response, self.product_url)
        self.assertRedirects(create_requirement_response, self.product_url)
        self.assertTrue(
            ProductFee.objects.get(name="Initial fee").is_active
        )

        fee = ProductFee.objects.create(
            product=self.product,
            name="Application fee",
            amount="100.00",
        )
        requirement = ProductRequirement.objects.create(
            product=self.product,
            requirement_type=ProductRequirement.RequirementType.DOCUMENT,
            description="Proof of identity",
        )

        fee_response = self.client.post(
            self.product_url,
            {
                "action": "save_fee",
                "fee_id": fee.pk,
                "name": "Processing fee",
                "fee_type": ProductFee.FeeType.FIXED,
                "amount": "125.00",
                "is_upfront": "on",
                "is_active": "on",
            },
        )
        req_response = self.client.post(
            self.product_url,
            {
                "action": "save_requirement",
                "requirement_id": requirement.pk,
                "requirement_type": ProductRequirement.RequirementType.ELIGIBILITY,
                "description": "Applicant must provide proof of identity",
                "is_mandatory": "on",
                "display_order": "2",
            },
        )

        self.assertRedirects(fee_response, self.product_url)
        self.assertRedirects(req_response, self.product_url)
        fee.refresh_from_db()
        requirement.refresh_from_db()
        self.assertEqual(fee.name, "Processing fee")
        self.assertEqual(fee.amount, 125)
        self.assertEqual(requirement.requirement_type, ProductRequirement.RequirementType.ELIGIBILITY)
        self.assertEqual(requirement.display_order, 2)

        self.client.post(
            self.product_url,
            {"action": "delete_fee", "fee_id": fee.pk},
        )
        self.client.post(
            self.product_url,
            {"action": "delete_requirement", "requirement_id": requirement.pk},
        )

        self.assertFalse(ProductFee.objects.filter(pk=fee.pk).exists())
        self.assertFalse(ProductRequirement.objects.filter(pk=requirement.pk).exists())

    def test_product_categories_can_be_created_edited_and_archived(self):
        categories_url = reverse("administration:product_categories")
        response = self.client.post(
            categories_url,
            {
                "action": "create",
                "name": "Household",
                "slug": "",
                "description": "Financing information for households.",
                "icon": "home",
                "display_order": "1",
                "is_active": "on",
            },
        )

        self.assertRedirects(response, categories_url)
        category = ProductCategory.objects.get(name="Household")
        self.assertEqual(category.slug, "household")

        response = self.client.post(
            categories_url,
            {
                "action": "save",
                "category_id": category.pk,
                "name": "Household goals",
                "slug": "household-goals",
                "description": "Updated category details.",
                "icon": "home",
                "display_order": "3",
            },
        )

        self.assertRedirects(response, categories_url)
        category.refresh_from_db()
        self.assertEqual(category.name, "Household goals")
        self.assertFalse(category.is_active)

    def test_category_with_published_products_cannot_be_archived(self):
        self.product.status = Product.Status.PUBLISHED
        self.product.save(update_fields=["status"])

        response = self.client.post(
            reverse("administration:product_categories"),
            {
                "action": "save",
                "category_id": self.category.pk,
                "name": self.category.name,
                "slug": self.category.slug,
                "description": self.category.description,
                "icon": self.category.icon,
                "display_order": self.category.display_order,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.category.refresh_from_db()
        self.assertTrue(self.category.is_active)

    def test_product_manager_cannot_edit_fees_on_published_product(self):
        self.product.status = Product.Status.PUBLISHED
        self.product.save(update_fields=["status"])
        fee = ProductFee.objects.create(product=self.product, name="Service fee", amount="50")

        response = self.client.post(
            self.product_url,
            {
                "action": "save_fee",
                "fee_id": fee.pk,
                "name": "Changed service fee",
                "fee_type": ProductFee.FeeType.FIXED,
                "amount": "75",
                "is_upfront": "on",
                "is_active": "on",
            },
        )

        self.assertRedirects(response, reverse("administration:dashboard"))
        fee.refresh_from_db()
        self.assertEqual(fee.name, "Service fee")

"""
Product workflow tests — publishing lifecycle transitions and role gating
for material term changes.
"""

from django.test import TestCase
from django.urls import reverse

from .workflow import can_transition
from .models import Product, ProductCategory, ProductFee
from .forms import ProductFeeForm, ProductForm
from apps.accounts.models import User
from apps.accounts.permissions import (
    can_edit_products, can_review_products, can_publish_products,
)


class ProductTransitionTests(TestCase):
    def test_happy_path_to_published(self):
        self.assertTrue(can_transition("draft", "pending_review"))
        self.assertTrue(can_transition("pending_review", "approved"))
        self.assertTrue(can_transition("approved", "published"))

    def test_reviewer_can_return_for_revision(self):
        self.assertTrue(can_transition("pending_review", "draft"))
        self.assertTrue(can_transition("approved", "draft"))

    def test_draft_cannot_be_published_directly(self):
        self.assertFalse(can_transition("draft", "published"))
        self.assertFalse(can_transition("pending_review", "published"))

    def test_published_can_be_suspended_and_resumed(self):
        self.assertTrue(can_transition("published", "suspended"))
        self.assertTrue(can_transition("suspended", "published"))

    def test_archived_is_terminal(self):
        self.assertFalse(can_transition("archived", "draft"))
        self.assertFalse(can_transition("archived", "published"))


class ProductRoleTests(TestCase):
    def test_product_manager_can_edit_and_submit(self):
        user = User(role=User.Role.PRODUCT_MANAGER)
        self.assertTrue(can_edit_products(user))
        self.assertTrue(can_review_products(user))
        self.assertFalse(can_publish_products(user))

    def test_marketing_cannot_touch_product_terms(self):
        user = User(role=User.Role.MARKETING_MANAGER)
        self.assertFalse(can_edit_products(user))
        self.assertFalse(can_review_products(user))
        self.assertFalse(can_publish_products(user))

    def test_only_publishing_roles_publish(self):
        editor = User(role=User.Role.WEBSITE_MANAGER)
        admin = User(role=User.Role.SYSTEM_ADMIN)
        self.assertFalse(can_publish_products(editor))
        self.assertTrue(can_publish_products(admin))


class ProductModelTests(TestCase):
    def test_slug_generated_from_name(self):
        cat = ProductCategory.objects.create(name="Test Category")
        product = Product.objects.create(
            name="Emergency Cash Loan", code="TST-001", category=cat,
            short_description="x", description="y",
        )
        self.assertEqual(product.slug, "emergency-cash-loan")
        self.assertEqual(product.status, Product.Status.DRAFT)


class PublicProductListingTests(TestCase):
    def test_empty_catalogue_has_a_truthful_contact_path(self):
        response = self.client.get(reverse("products:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No financing products are currently listed")
        self.assertContains(response, reverse("contact:contact"))

    def test_empty_search_results_offer_filter_reset(self):
        response = self.client.get(reverse("products:list"), {"q": "not-listed"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No products match these filters")
        self.assertContains(response, "Clear filters")

    def test_filters_are_exposed_and_preserved_across_pagination(self):
        category = ProductCategory.objects.create(name="Business Financing")
        for index in range(13):
            Product.objects.create(
                name=f"Growth Financing {index:02}",
                code=f"GROWTH-{index:02}",
                category=category,
                target_customer=Product.CustomerType.BUSINESS_OWNER,
                short_description="Financing for business growth.",
                description="Business growth financing details.",
                status=Product.Status.PUBLISHED,
            )

        Product.objects.create(
            name="Growth Financing for Everyone",
            code="GROWTH-ALL",
            category=category,
            target_customer=Product.CustomerType.ALL,
            short_description="Financing for everyone.",
            description="General financing details.",
            status=Product.Status.PUBLISHED,
        )
        Product.objects.create(
            name="Growth Financing Draft",
            code="GROWTH-DRAFT",
            category=category,
            target_customer=Product.CustomerType.BUSINESS_OWNER,
            short_description="Draft product.",
            description="Draft details.",
            status=Product.Status.DRAFT,
        )

        response = self.client.get(
            reverse("products:list"),
            {
                "q": "Growth Financing",
                "category": category.slug,
                "customer_type": Product.CustomerType.BUSINESS_OWNER,
                "page": 2,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["paginator"].count, 14)
        self.assertEqual(len(response.context["products"]), 2)
        self.assertIn(
            "Growth Financing for Everyone",
            [product.name for product in response.context["products"]],
        )
        self.assertContains(response, "Search products")
        self.assertContains(response, "Customer type")
        self.assertNotContains(response, 'value="all"')
        self.assertContains(
            response,
            f"q=Growth+Financing&amp;category={category.slug}"
            f"&amp;customer_type={Product.CustomerType.BUSINESS_OWNER}&amp;page=1",
        )


class PublicProductSeoTests(TestCase):
    def test_product_metadata_uses_configured_fields_and_canonical_path(self):
        category = ProductCategory.objects.create(name="Business Financing")
        product = Product.objects.create(
            name="Growth Loan",
            code="SEO-GROWTH",
            category=category,
            short_description="Flexible financing for growing businesses.",
            description="Product details.",
            status=Product.Status.PUBLISHED,
            meta_title="Growth Loan for Businesses",
            meta_description="Understand the terms and eligibility for this business loan.",
        )

        response = self.client.get(f"{product.get_absolute_url()}?utm_source=newsletter")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="home-hero-panel')
        self.assertContains(response, "<title>Growth Loan for Businesses | Kitale Capital</title>", html=True)
        self.assertContains(
            response,
            '<meta name="description" content="Understand the terms and eligibility for this business loan." />',
            html=True,
        )
        self.assertContains(
            response,
            f'<link rel="canonical" href="http://localhost:8000{product.get_absolute_url()}" />',
            html=True,
        )
        self.assertContains(response, '<meta property="og:type" content="product" />', html=True)
        self.assertContains(
            response,
            '<meta property="og:title" content="Growth Loan for Businesses" />',
            html=True,
        )
        self.assertNotContains(response, "utm_source")

    def test_product_search_matches_description_and_category(self):
        category = ProductCategory.objects.create(name="Agriculture Finance")
        Product.objects.create(
            name="Seasonal Plan",
            code="SEO-AGRI",
            category=category,
            short_description="Flexible funding.",
            description="Finance for crop inputs and harvest costs.",
            status=Product.Status.PUBLISHED,
        )

        by_description = self.client.get(reverse("products:list"), {"q": "crop inputs"})
        by_category = self.client.get(reverse("products:list"), {"q": "Agriculture"})

        self.assertContains(by_description, "Seasonal Plan")
        self.assertContains(by_category, "Seasonal Plan")


class ProductPricingConfigurationTests(TestCase):
    def setUp(self):
        self.category = ProductCategory.objects.create(name="Short Term")

    def test_non_monthly_product_cannot_enable_monthly_calculator(self):
        form = ProductForm(data={
            "name": "Weekly Loan",
            "code": "WEEKLY-LOAN",
            "category": self.category.pk,
            "target_customer": Product.CustomerType.ALL,
            "short_description": "Short-term finance.",
            "description": "Short-term finance details.",
            "minimum_amount": "1000.00",
            "maximum_amount": "10000.00",
            "minimum_term": "1",
            "maximum_term": "8",
            "term_unit": Product.TermUnit.WEEKS,
            "interest_type": Product.InterestType.FLAT,
            "interest_rate": "2.0",
            "calculator_enabled": "on",
        })

        self.assertFalse(form.is_valid())
        self.assertIn("calculator_enabled", form.errors)

    def test_negative_fee_amount_is_rejected(self):
        form = ProductFeeForm(data={
            "name": "Invalid fee",
            "fee_type": ProductFee.FeeType.FIXED,
            "amount": "-1.00",
            "is_upfront": "on",
        })

        self.assertFalse(form.is_valid())
        self.assertIn("amount", form.errors)

    def test_non_monthly_product_offers_quote_instead_of_monthly_estimate(self):
        product = Product.objects.create(
            name="Weekly Loan",
            code="WEEKLY-PUBLIC",
            category=self.category,
            short_description="Short-term finance.",
            description="Short-term finance details.",
            minimum_term=1,
            maximum_term=8,
            term_unit=Product.TermUnit.WEEKS,
            calculator_enabled=True,
            status=Product.Status.PUBLISHED,
        )
        ProductFee.objects.create(
            product=product,
            name="Processing charge",
            amount="500",
            is_upfront=True,
        )
        ProductFee.objects.create(
            product=product,
            name="Service fee",
            fee_type=ProductFee.FeeType.PERCENTAGE,
            amount="2",
            is_upfront=False,
        )

        response = self.client.get(product.get_absolute_url())

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Request a Quote")
        self.assertContains(response, "0.00% per month")
        self.assertContains(response, "Due upfront")
        self.assertContains(response, "Included in instalments")
        self.assertContains(response, "2% of principal")
        self.assertNotContains(response, "Calculate Repayment")
        self.assertContains(response, "measured in weeks")

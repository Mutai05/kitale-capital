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
    def test_listing_shows_published_product_facts_and_only_available_categories(self):
        category = ProductCategory.objects.create(name="Business Finance")
        ProductCategory.objects.create(name="Empty Category")
        product = Product.objects.create(
            name="Business Growth Finance",
            code="LIST-GROWTH",
            category=category,
            target_customer=Product.CustomerType.BUSINESS_OWNER,
            short_description="Financing information for eligible businesses.",
            description="Review the published product terms.",
            minimum_amount="10000",
            maximum_amount="50000",
            minimum_term=3,
            maximum_term=12,
            term_unit=Product.TermUnit.MONTHS,
            interest_type=Product.InterestType.REDUCING,
            status=Product.Status.PUBLISHED,
        )

        response = self.client.get(
            reverse("products:list"),
            {"category": category.slug},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, product.name)
        self.assertEqual(
            list(response.context["categories"].values_list("name", flat=True)),
            [category.name],
        )
        self.assertContains(response, "KES 10,000 – 50,000")
        self.assertContains(response, "3-12 months")
        self.assertContains(response, "Reducing Balance")
        self.assertContains(response, "Business Owner")
        self.assertContains(
            response,
            'aria-label="Published financing products. Scroll horizontally to view every result."',
        )
        self.assertContains(response, 'aria-current="true"')
        self.assertNotContains(response, "Empty Category")

    def test_empty_catalogue_has_a_truthful_contact_path(self):
        response = self.client.get(reverse("products:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No financing products are currently listed")
        self.assertContains(response, "Only published products with reviewed details appear in this catalogue")
        self.assertContains(response, reverse("faqs:list"))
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


class PublicProductDetailContentTests(TestCase):
    def setUp(self):
        self.category = ProductCategory.objects.create(name="Business Finance")

    def test_textual_document_requirements_render_without_structured_requirement_rows(self):
        product = Product.objects.create(
            name="Business Starter Finance",
            code="DETAIL-REQ",
            category=self.category,
            short_description="Information for business owners.",
            description="Review the product information.",
            requirements="Proof of identity and a current business record.",
            status=Product.Status.PUBLISHED,
        )

        response = self.client.get(product.get_absolute_url())

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Required Documents")
        self.assertContains(response, "Proof of identity and a current business record.")

    def test_missing_monthly_product_range_does_not_render_unusable_calculator(self):
        product = Product.objects.create(
            name="Business Finance",
            code="DETAIL-RANGE",
            category=self.category,
            short_description="Information for businesses.",
            description="Review the product information.",
            calculator_enabled=True,
            status=Product.Status.PUBLISHED,
        )

        response = self.client.get(product.get_absolute_url())

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Contact for range")
        self.assertContains(response, "A calculator estimate is not available until this product has a published financing range.")
        self.assertNotContains(response, 'name="amount"')
        self.assertContains(response, "Request a Quote")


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
        self.assertContains(response, "Contact for current details")
        self.assertNotContains(response, "0.00% per month")
        self.assertContains(response, "Due upfront")
        self.assertContains(response, "Included in instalments")
        self.assertContains(response, "2% of principal")
        self.assertNotContains(response, "Calculate Repayment")
        self.assertContains(response, "measured in weeks")


class PublicProductPricingPageTests(TestCase):
    def setUp(self):
        self.category = ProductCategory.objects.create(name="Business Finance")

    def test_page_lists_published_terms_and_active_fees_only(self):
        product = Product.objects.create(
            name="Business Growth Finance",
            code="PRICE-GROWTH",
            category=self.category,
            short_description="Financing for business growth.",
            description="Review the product details.",
            minimum_amount="10000",
            maximum_amount="50000",
            minimum_term=3,
            maximum_term=12,
            interest_type=Product.InterestType.REDUCING,
            interest_rate="2.5",
            status=Product.Status.PUBLISHED,
        )
        ProductFee.objects.create(
            product=product,
            name="Processing charge",
            amount="850",
            is_upfront=True,
        )
        ProductFee.objects.create(
            product=product,
            name="Inactive charge",
            amount="100",
            is_active=False,
        )
        Product.objects.create(
            name="Draft Business Finance",
            code="PRICE-DRAFT",
            category=self.category,
            short_description="Draft details.",
            description="Not for public display.",
            interest_rate="1.5",
            status=Product.Status.DRAFT,
        )

        response = self.client.get(reverse("products:pricing"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Business Growth Finance")
        self.assertContains(response, "2.50% per month")
        self.assertContains(response, "Processing charge")
        self.assertContains(response, "KES 850.00")
        self.assertContains(response, f"?product={product.pk}")
        self.assertNotContains(response, "Inactive charge")
        self.assertNotContains(response, "Draft Business Finance")

    def test_empty_pricing_page_offers_contact_path(self):
        response = self.client.get(reverse("products:pricing"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No products are currently published")
        self.assertContains(response, "Missing information is not treated as a zero-cost offer")
        self.assertContains(response, reverse("contact:contact"))

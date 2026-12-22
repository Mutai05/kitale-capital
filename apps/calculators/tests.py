"""
Calculators — unit tests for the backend loan calculation engine.

All arithmetic is Decimal; the tests assert exact quantised values so any
regression in the money math fails loudly.
"""

from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.products.models import Product, ProductCategory, ProductFee
from .services import calculate


D = Decimal


class FlatRateCalculationTests(TestCase):
    def test_flat_rate_totals(self):
        result = calculate(
            principal=D("100000"),
            monthly_rate=D("2"),
            num_instalments=12,
            interest_type="flat",
            fees=D("2000"),
        )
        self.assertIsNone(result.error)
        # I = 100000 * 0.02 * 12 = 24000
        self.assertEqual(result.total_interest, D("24000.00"))
        # T = 100000 + 24000 + 2000 = 126000
        self.assertEqual(result.total_repayment, D("126000.00"))
        # M = 126000 / 12 = 10500
        self.assertEqual(result.periodic_instalment, D("10500.00"))
        self.assertEqual(len(result.schedule), 12)

    def test_flat_rate_schedule_sums_to_total(self):
        result = calculate(
            principal=D("50000"),
            monthly_rate=D("3"),
            num_instalments=6,
            interest_type="flat",
        )
        paid = sum((r.total_payment for r in result.schedule), D("0"))
        self.assertLessEqual(abs(paid - result.total_repayment), D("1.00"))


class ReducingBalanceCalculationTests(TestCase):
    def test_reducing_balance_instalment(self):
        result = calculate(
            principal=D("300000"),
            monthly_rate=D("3"),
            num_instalments=12,
            interest_type="reducing",
        )
        self.assertIsNone(result.error)
        # Amortisation: instalment must exceed principal/12 and be below the flat equivalent
        self.assertGreater(result.periodic_instalment, D("25000.00"))
        flat = calculate(D("300000"), D("3"), 12, "flat")
        self.assertLess(result.periodic_instalment, flat.periodic_instalment)
        self.assertEqual(len(result.schedule), 12)
        # Balance must amortise to zero
        self.assertEqual(result.schedule[-1].closing_balance, D("0.00"))

    def test_zero_interest_reducing_balance(self):
        result = calculate(
            principal=D("120000"),
            monthly_rate=D("0"),
            num_instalments=12,
            interest_type="reducing",
        )
        self.assertIsNone(result.error)
        self.assertEqual(result.periodic_instalment, D("10000.00"))
        self.assertEqual(result.total_interest, D("0.00"))

    def test_instalment_fees_are_counted_once_and_upfront_fees_are_separate(self):
        result = calculate(
            principal=D("12000"),
            monthly_rate=D("0"),
            num_instalments=3,
            interest_type="reducing",
            fees=D("300"),
            upfront_fees=D("600"),
        )

        schedule_total = sum(
            (row.total_payment for row in result.schedule),
            D("0"),
        )
        self.assertEqual(result.periodic_instalment, D("4100.00"))
        self.assertEqual(schedule_total, D("12300.00"))
        self.assertEqual(result.total_fees, D("900.00"))
        self.assertEqual(result.upfront_fees, D("600.00"))
        self.assertEqual(result.total_repayment, D("12900.00"))


class ValidationTests(TestCase):
    def test_rejects_zero_principal(self):
        result = calculate(D("0"), D("2"), 12, "flat")
        self.assertIsNotNone(result.error)

    def test_rejects_zero_instalments(self):
        result = calculate(D("1000"), D("2"), 0, "flat")
        self.assertIsNotNone(result.error)

    def test_rejects_negative_rate(self):
        result = calculate(D("1000"), D("-2"), 12, "flat")
        self.assertIsNotNone(result.error)

    def test_money_uses_decimal_not_float(self):
        result = calculate(D("100000"), D("2.5"), 12, "flat")
        self.assertIsInstance(result.periodic_instalment, Decimal)


class InterestOnlyAndBulletTests(TestCase):
    def test_interest_only_final_payment_contains_principal(self):
        result = calculate(
            D("100000"), D("2"), 12, "interest_only", D("1200")
        )
        self.assertIsNone(result.error)
        self.assertEqual(len(result.schedule), 12)
        self.assertEqual(result.total_interest, D("24000.00"))
        self.assertEqual(result.schedule[-1].principal_payment, D("100000.00"))
        self.assertEqual(result.schedule[-1].closing_balance, D("0.00"))

    def test_bullet_reconciles_to_total_repayment(self):
        result = calculate(
            D("50000"), D("3"), 10, "bullet", D("500")
        )
        schedule_total = sum(
            (row.total_payment for row in result.schedule),
            D("0"),
        )
        self.assertEqual(result.schedule[-1].principal_payment, D("50000.00"))
        self.assertLessEqual(
            abs(schedule_total - result.total_repayment),
            D("1.00"),
        )


class CalculatorEstimateViewTests(TestCase):
    def setUp(self):
        from django.core.cache import cache

        cache.clear()
        category = ProductCategory.objects.create(name="Business")
        self.product = Product.objects.create(
            name="Business Loan",
            code="BUS-CALC",
            category=category,
            short_description="Business finance.",
            description="Business finance details.",
            minimum_amount=D("1000"),
            maximum_amount=D("50000"),
            minimum_term=1,
            maximum_term=12,
            interest_rate=D("2"),
            status=Product.Status.PUBLISHED,
        )
        ProductFee.objects.create(
            product=self.product,
            name="Processing charge",
            amount=D("1000"),
            is_upfront=True,
        )
        ProductFee.objects.create(
            product=self.product,
            name="Monthly service charge",
            fee_type=ProductFee.FeeType.PERCENTAGE,
            amount=D("2"),
            is_upfront=False,
        )

    def test_calculator_empty_catalogue_offers_support_instead_of_invalid_form(self):
        self.product.status = Product.Status.DRAFT
        self.product.save(update_fields=["status"])

        response = self.client.get(reverse("calculators:calculator"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Online estimates are not available right now")
        self.assertContains(response, reverse("products:list"))
        self.assertContains(response, reverse("contact:contact"))
        self.assertNotContains(response, "Calculate Repayment")

    def test_calculator_uses_the_shared_light_hero_and_result_preview(self):
        response = self.client.get(reverse("calculators:calculator"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "home-hero-panel")
        self.assertContains(response, "Set up your estimate")
        self.assertContains(response, "Calculate my estimate")
        self.assertContains(response, "Your estimate will appear here")

    def test_upfront_fees_do_not_inflate_monthly_instalment(self):
        response = self.client.post(
            reverse("calculators:estimate"),
            {
                "product_id": self.product.pk,
                "amount": "10000",
                "months": "6",
            },
            HTTP_HX_REQUEST="true",
        )

        self.assertEqual(response.status_code, 200)
        record = self.product.calculation_records.get()
        self.assertEqual(record.total_fees, D("1200.00"))
        self.assertEqual(record.upfront_fees, D("1000.00"))
        self.assertEqual(record.periodic_instalment, D("1900.00"))
        self.assertEqual(record.total_repayment, D("12400.00"))
        self.assertContains(response, "Upfront fees are shown separately")
        self.assertContains(response, "2.00% per month")
        self.assertContains(response, "KES 1,900.00")
        self.assertContains(response, "KES 12,400.00")
        self.assertContains(response, "Instalment breakdown")
        self.assertContains(response, "First instalment")
        self.assertContains(response, "Final instalment")
        self.assertContains(response, "KES 1,666.67")

    def test_standard_post_returns_full_page_and_preserves_inputs(self):
        response = self.client.post(
            reverse("calculators:estimate"),
            {
                "product_id": self.product.pk,
                "amount": "10000.50",
                "months": "6",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Loan Repayment Calculator")
        self.assertContains(response, 'value="10000.50"')
        self.assertContains(response, 'id="calc-result"')
        self.assertContains(response, "KES 1,900.10")

    def test_non_monthly_product_cannot_use_monthly_estimator(self):
        self.product.term_unit = Product.TermUnit.WEEKS
        self.product.save(update_fields=["term_unit"])

        page = self.client.get(reverse("calculators:calculator"))
        self.assertNotContains(page, self.product.name)

        response = self.client.post(
            reverse("calculators:estimate"),
            {
                "product_id": self.product.pk,
                "amount": "10000",
                "months": "6",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "monthly products only")
        self.assertFalse(self.product.calculation_records.exists())

    def test_malformed_product_id_returns_form_feedback(self):
        response = self.client.post(
            reverse("calculators:estimate"),
            {"product_id": "not-a-product", "amount": "10000", "months": "6"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Please select a valid product.")

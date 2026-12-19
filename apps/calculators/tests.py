"""
Calculators — unit tests for the backend loan calculation engine.

All arithmetic is Decimal; the tests assert exact quantised values so any
regression in the money math fails loudly.
"""

from decimal import Decimal

from django.test import TestCase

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

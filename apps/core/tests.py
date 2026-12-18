"""
Core service tests — transaction-safe reference generation.
"""

from django.test import TestCase
from decimal import Decimal as D

from apps.applications.models import LoanApplication
from apps.customers.models import Customer
from apps.support.models import SupportTicket
from apps.contact.models import ContactEnquiry
from .services import generate_reference


class ReferenceGenerationTests(TestCase):
    def test_application_reference_format(self):
        ref = generate_reference("KC-APP", LoanApplication)
        self.assertTrue(ref.startswith("KC-APP-"))
        self.assertRegex(ref, r"^KC-APP-\d{4}-\d{6}$")

    def test_customer_reference_uses_customer_number_field(self):
        ref = generate_reference("KC-CUS", Customer, field_name="customer_number", with_year=False)
        self.assertRegex(ref, r"^KC-CUS-\d{6}$")

    def test_sequences_increment(self):
        first = generate_reference("KC-APP", LoanApplication)
        LoanApplication(reference=first, first_name="Seq", last_name="Test",
                        phone="0700000001", requested_amount=D("1000")).save()
        second = generate_reference("KC-APP", LoanApplication)
        self.assertNotEqual(first, second)
        self.assertEqual(int(first.split("-")[-1]) + 1, int(second.split("-")[-1]))

    def test_prefixes_do_not_collide_across_models(self):
        app_ref = generate_reference("KC-APP", LoanApplication)
        tkt_ref = generate_reference("KC-TKT", SupportTicket)
        enq_ref = generate_reference("KC-ENQ", ContactEnquiry)
        self.assertTrue(tkt_ref.startswith("KC-TKT-"))
        self.assertTrue(enq_ref.startswith("KC-ENQ-"))
        self.assertTrue(app_ref.startswith("KC-APP-"))

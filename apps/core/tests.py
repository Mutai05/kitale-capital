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
from django.core.cache import cache
from django.test import RequestFactory, override_settings
from .ratelimit import rate_limit, _ip
import os
import tempfile
import time
from django.core.management import call_command
from django.conf import settings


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


class RateLimitTests(TestCase):
    def setUp(self):
        cache.clear()
        self.factory = RequestFactory()

    @override_settings(TRUSTED_PROXY_IPS={"10.0.0.1"})
    def test_trusted_proxy_uses_forwarded_address(self):
        request = self.factory.get("/", HTTP_X_FORWARDED_FOR="197.1.2.3", REMOTE_ADDR="10.0.0.1")
        self.assertEqual(_ip(request), "197.1.2.3")

    @override_settings(TRUSTED_PROXY_IPS=set())
    def test_untrusted_proxy_uses_remote_address(self):
        request = self.factory.get("/", HTTP_X_FORWARDED_FOR="197.1.2.3", REMOTE_ADDR="10.0.0.1")
        self.assertEqual(_ip(request), "10.0.0.1")

    def test_limit_rejects_requests_over_limit(self):
        request = self.factory.get("/", REMOTE_ADDR="127.0.0.8")
        self.assertFalse(rate_limit(request, "test", limit=2, window=60))
        self.assertFalse(rate_limit(request, "test", limit=2, window=60))
        self.assertTrue(rate_limit(request, "test", limit=2, window=60))


class WizardDocumentCleanupTests(TestCase):
    def test_cleanup_removes_only_expired_wizard_files(self):
        with tempfile.TemporaryDirectory() as private_root:
            wizard_dir = os.path.join(private_root, "wizard")
            os.makedirs(wizard_dir)
            old_path = os.path.join(wizard_dir, "old.pdf")
            new_path = os.path.join(wizard_dir, "new.pdf")
            with open(old_path, "wb") as handle:
                handle.write(b"old")
            with open(new_path, "wb") as handle:
                handle.write(b"new")
            old_time = time.time() - (48 * 3600)
            os.utime(old_path, (old_time, old_time))

            with self.settings(PRIVATE_STORAGE_ROOT=private_root):
                call_command("cleanup_wizard_documents", hours=24)

            self.assertFalse(os.path.exists(old_path))
            self.assertTrue(os.path.exists(new_path))

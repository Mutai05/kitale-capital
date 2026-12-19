from django.test import TestCase
from django.utils import timezone
from apps.accounts.models import User
from apps.customers.models import Customer

class CustomerDuplicateReviewTests(TestCase):
    def test_duplicate_resolution_can_be_recorded(self):
        reviewer = User.objects.create_user(
            email="reviewer@example.com",
            password="StrongPassword1!",
            first_name="Duplicate",
            last_name="Reviewer",
        )
        customer = Customer.objects.create(
            first_name="Jane",
            last_name="Doe",
            phone="0712340000",
        )
        customer.duplicate_status = Customer.DuplicateStatus.CONFIRMED_DUPLICATE
        customer.duplicate_review_notes = "Matches existing customer record."
        customer.duplicate_reviewed_by = reviewer
        customer.duplicate_reviewed_at = timezone.now()
        customer.save()

        customer.refresh_from_db()
        self.assertEqual(customer.duplicate_status, "confirmed_duplicate")
        self.assertEqual(customer.duplicate_reviewed_by, reviewer)

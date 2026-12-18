"""
Product workflow tests — publishing lifecycle transitions and role gating
for material term changes.
"""

from django.test import TestCase

from .workflow import can_transition
from .models import Product, ProductCategory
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

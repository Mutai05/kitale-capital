"""
products/workflow.py — product publishing lifecycle.

Financial product terms must never become publicly active merely because a
staff member changed a number. Draft → Pending Review → Approved → Published
is enforced here and paired with role gating from accounts.permissions.
"""

from .models import Product

ALLOWED_TRANSITIONS = {
    Product.Status.DRAFT: {
        Product.Status.PENDING_REVIEW,
        Product.Status.ARCHIVED,
    },
    Product.Status.PENDING_REVIEW: {
        Product.Status.DRAFT,        # returned for revision
        Product.Status.APPROVED,
    },
    Product.Status.APPROVED: {
        Product.Status.PUBLISHED,
        Product.Status.DRAFT,        # returned before publishing
    },
    Product.Status.PUBLISHED: {
        Product.Status.SUSPENDED,
        Product.Status.ARCHIVED,
    },
    Product.Status.SUSPENDED: {
        Product.Status.PUBLISHED,   # resumed without re-approval
        Product.Status.ARCHIVED,
    },
    Product.Status.ARCHIVED: set(),
}


def can_transition(current: str, target: str) -> bool:
    return target in ALLOWED_TRANSITIONS.get(current, set())

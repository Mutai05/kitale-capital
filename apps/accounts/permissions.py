"""
accounts/permissions.py — role-based permission sets.

Menu visibility is never the security boundary. These sets are consulted
server-side by every mutating view in the administration dashboard.
"""

from .models import User
from django.db.models import Q


def has_any_role(user, roles) -> bool:
    return bool(user and user.is_authenticated and getattr(user, "role", None) in roles)


# ── Product lifecycle ────────────────────────────────────────────────────────
# Who may create/edit product drafts and submit them for review.
PRODUCT_EDIT_ROLES = {
    User.Role.PRODUCT_MANAGER,
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
}
# Who may approve or return a product pending review.
PRODUCT_REVIEW_ROLES = {
    User.Role.PRODUCT_MANAGER,
    User.Role.SUPER_ADMIN,
}
# Who may publish, suspend, or archive a product.
PRODUCT_PUBLISH_ROLES = {
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
}

# ── Application decisions ─────────────────────────────────────────────────────
# Only these roles may record Approved / Declined outcomes.
APPLICATION_DECISION_ROLES = {
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
    User.Role.PRODUCT_MANAGER,
}
# Roles allowed to assign applications to officers.
APPLICATION_ASSIGN_ROLES = {
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
    User.Role.APPLICATION_OFFICER,
    User.Role.BRANCH_MANAGER,
    User.Role.PRODUCT_MANAGER,
}

# ── Support management ───────────────────────────────────────────────────────
TICKET_MANAGE_ROLES = {
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
    User.Role.CUSTOMER_SUPPORT,
    User.Role.BRANCH_MANAGER,
}

# ── Helpers used by views ─────────────────────────────────────────────────────

def can_edit_products(user) -> bool:
    return has_any_role(user, PRODUCT_EDIT_ROLES)


def can_review_products(user) -> bool:
    return has_any_role(user, PRODUCT_REVIEW_ROLES)


def can_publish_products(user) -> bool:
    return has_any_role(user, PRODUCT_PUBLISH_ROLES)


def can_decide_applications(user) -> bool:
    return has_any_role(user, APPLICATION_DECISION_ROLES)


def can_assign_applications(user) -> bool:
    return has_any_role(user, APPLICATION_ASSIGN_ROLES)


def can_manage_tickets(user) -> bool:
    return has_any_role(user, TICKET_MANAGE_ROLES)


def branch_scope(user):
    """
    Return the Branch a user is branch-scoped to, or None.

    Branch managers see only records tied to their own branch; every other
    admin role sees the full registry.
    """
    if not user or not user.is_authenticated:
        return None
    if user.role == User.Role.BRANCH_MANAGER:
        return getattr(user, "branch", None)
    return None


def apply_branch_scope(queryset, user, branch_fields, user_fields=()):
    """Restrict a queryset to a branch manager's branch and assigned records."""
    if not user or not user.is_authenticated or user.role != User.Role.BRANCH_MANAGER:
        return queryset

    branch = branch_scope(user)
    if branch is None:
        return queryset.none()

    scope = Q()
    for field in branch_fields:
        value = branch.pk if field in {"pk", "id"} else branch
        scope |= Q(**{field: value})
    for field in user_fields:
        scope |= Q(**{field: user})
    return queryset.filter(scope).distinct()

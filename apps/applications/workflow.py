"""
applications/workflow.py — permitted application status transitions.

Staff cannot move an application to an arbitrary status. The view layer
consults this table and the role rules in accounts.permissions before
persisting any change.
"""

from .models import LoanApplication

# decision statuses only a authorised decision-maker may set
DECISION_STATUSES = {
    LoanApplication.Status.APPROVED,
    LoanApplication.Status.DECLINED,
}

ALLOWED_TRANSITIONS = {
    LoanApplication.Status.NEW: {
        LoanApplication.Status.CONTACT_PENDING,
        LoanApplication.Status.CONTACTED,
        LoanApplication.Status.WITHDRAWN,
    },
    LoanApplication.Status.CONTACT_PENDING: {
        LoanApplication.Status.CONTACTED,
        LoanApplication.Status.CLOSED,
    },
    LoanApplication.Status.CONTACTED: {
        LoanApplication.Status.DOCUMENTS_REQUESTED,
        LoanApplication.Status.UNDER_REVIEW,
        LoanApplication.Status.WITHDRAWN,
    },
    LoanApplication.Status.DOCUMENTS_REQUESTED: {
        LoanApplication.Status.UNDER_REVIEW,
        LoanApplication.Status.CONTACT_PENDING,
        LoanApplication.Status.WITHDRAWN,
    },
    LoanApplication.Status.UNDER_REVIEW: {
        LoanApplication.Status.ASSESSMENT,
        LoanApplication.Status.REFERRED,
        LoanApplication.Status.CLOSED,
    },
    LoanApplication.Status.ASSESSMENT: {
        LoanApplication.Status.APPROVED,
        LoanApplication.Status.DECLINED,
        LoanApplication.Status.REFERRED,
    },
    LoanApplication.Status.REFERRED: {
        LoanApplication.Status.UNDER_REVIEW,
        LoanApplication.Status.ASSESSMENT,
        LoanApplication.Status.CLOSED,
    },
    LoanApplication.Status.APPROVED: {LoanApplication.Status.CLOSED},
    LoanApplication.Status.DECLINED: {LoanApplication.Status.CLOSED},
    LoanApplication.Status.WITHDRAWN: {LoanApplication.Status.CLOSED},
    LoanApplication.Status.CLOSED: set(),
}


def can_transition(current: str, target: str) -> bool:
    """Whether the workflow permits moving from current to target."""
    return target in ALLOWED_TRANSITIONS.get(current, set())

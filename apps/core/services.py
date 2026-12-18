"""
core/services.py

Shared business services used across apps.
"""

from django.db import transaction
from django.utils import timezone


def generate_reference(prefix: str, model_class, field_name: str = "reference", with_year: bool = True) -> str:
    """
    Generate a unique, zero-padded reference number.

    Uses SELECT FOR UPDATE inside a transaction to prevent duplicates
    under concurrent submissions.

    Year-scoped formats (with_year=True):
        KC-APP-2026-000001   applications, tickets, enquiries
    Flat formats (with_year=False):
        KC-CUS-000001        customers
    """
    year = timezone.now().year
    base = f"{prefix}-{year}-" if with_year else f"{prefix}-"

    with transaction.atomic():
        # Find the highest existing reference for this scope
        existing = (
            model_class.objects
            .filter(**{f"{field_name}__startswith": base})
            .order_by(f"-{field_name}")
            .select_for_update()
            .values_list(field_name, flat=True)
            .first()
        )
        if existing:
            try:
                last_seq = int(existing.split("-")[-1])
            except (ValueError, IndexError):
                last_seq = 0
        else:
            last_seq = 0

        return f"{base}{str(last_seq + 1).zfill(6)}"


def get_client_ip(request) -> str:
    """Extract the real client IP from the request."""
    x_forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded:
        return x_forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")

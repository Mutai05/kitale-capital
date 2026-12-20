"""
calculators/models.py — estimate snapshots.

A CalculationRecord captures the product configuration used for an estimate
so an application can reference the terms the customer actually saw.
"""

import uuid
from decimal import Decimal
from django.db import models


class CalculationRecord(models.Model):
    reference = models.CharField(max_length=40, unique=True, blank=True)
    product = models.ForeignKey(
        "products.Product", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="calculation_records",
    )
    # Snapshot of the product configuration at calculation time
    product_name = models.CharField(max_length=200)
    interest_type = models.CharField(max_length=30)
    interest_rate = models.DecimalField(max_digits=7, decimal_places=4)
    principal = models.DecimalField(max_digits=14, decimal_places=2)
    num_instalments = models.PositiveIntegerField()
    total_fees = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0"))
    upfront_fees = models.DecimalField(
        max_digits=14, decimal_places=2, null=True, blank=True,
    )
    # Results
    periodic_instalment = models.DecimalField(max_digits=14, decimal_places=2)
    total_interest = models.DecimalField(max_digits=14, decimal_places=2)
    total_repayment = models.DecimalField(max_digits=14, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Calculation Record"
        verbose_name_plural = "Calculation Records"
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = f"KC-CAL-{uuid.uuid4().hex[:10].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.reference} — {self.product_name}"

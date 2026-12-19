"""
customers/models.py
"""

from django.db import models
from django.utils import timezone


class Customer(models.Model):
    """Central customer/prospect record."""

    class CustomerType(models.TextChoices):
        INDIVIDUAL = "individual", "Individual"
        SALARIED = "salaried", "Salaried Employee"
        BUSINESS_OWNER = "business_owner", "Business Owner"
        BUSINESS = "business", "Business"
        COMPANY = "company", "Company"
        INSTITUTION = "institution", "Institution"
        ORGANISATION = "organisation", "Organisation"
        PROPERTY_OWNER = "property_owner", "Property Owner"
        TENANT = "tenant", "Tenant"
        VEHICLE_OWNER = "vehicle_owner", "Vehicle Owner"
        FARMER = "farmer", "Farmer"

    class Status(models.TextChoices):
        PROSPECT = "prospect", "Prospect"
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"
        BLACKLISTED = "blacklisted", "Blacklisted"

    class DuplicateStatus(models.TextChoices):
        NOT_REVIEWED = "not_reviewed", "Not Reviewed"
        CONFIRMED_UNIQUE = "confirmed_unique", "Confirmed Unique"
        CONFIRMED_DUPLICATE = "confirmed_duplicate", "Confirmed Duplicate"
        MERGED = "merged", "Merged"

    # Reference
    customer_number = models.CharField(max_length=30, unique=True, blank=True)

    # Identity
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100)

    # Contact
    phone = models.CharField(max_length=20, db_index=True)
    alternative_phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True, db_index=True)

    # Location
    county = models.CharField(max_length=100, blank=True)
    town = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)

    # Classification
    customer_type = models.CharField(
        max_length=30, choices=CustomerType.choices, default=CustomerType.INDIVIDUAL
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PROSPECT
    )

    # Employment / Business
    employer = models.CharField(max_length=200, blank=True)
    employment_type = models.CharField(max_length=100, blank=True)
    job_title = models.CharField(max_length=200, blank=True)
    business_name = models.CharField(max_length=200, blank=True)
    business_type = models.CharField(max_length=100, blank=True)
    business_location = models.CharField(max_length=200, blank=True)

    # Assigned staff
    assigned_officer = models.ForeignKey(
        "accounts.User",
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="assigned_customers",
    )
    preferred_branch = models.ForeignKey(
        "branches.Branch",
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="customers",
    )

    duplicate_status = models.CharField(
        max_length=30,
        choices=DuplicateStatus.choices,
        default=DuplicateStatus.NOT_REVIEWED,
        db_index=True,
    )
    duplicate_review_notes = models.TextField(blank=True)
    duplicate_reviewed_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_duplicate_customers",
    )
    duplicate_reviewed_at = models.DateTimeField(null=True, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Customer"
        verbose_name_plural = "Customers"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.customer_number} — {self.get_full_name()}"

    def get_full_name(self):
        parts = [self.first_name, self.middle_name, self.last_name]
        return " ".join(p for p in parts if p).strip()

    def save(self, *args, **kwargs):
        if not self.customer_number:
            # Will be set by a signal or service after the first save
            pass
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse("administration:crm_customer_detail", kwargs={"pk": self.pk})


class CustomerNote(models.Model):
    """An internal note on a customer record."""

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="notes")
    author = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, related_name="customer_notes"
    )
    content = models.TextField()
    is_important = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Customer Note"
        verbose_name_plural = "Customer Notes"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Note on {self.customer} by {self.author}"


class CustomerConsent(models.Model):
    """Consent and communication preference records."""

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="consents")
    marketing_email = models.BooleanField(default=False)
    marketing_sms = models.BooleanField(default=False)
    marketing_whatsapp = models.BooleanField(default=False)
    privacy_notice_acknowledged = models.BooleanField(default=False)
    privacy_notice_date = models.DateTimeField(null=True, blank=True)
    recorded_at = models.DateTimeField(default=timezone.now)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        verbose_name = "Customer Consent"
        verbose_name_plural = "Customer Consents"
        ordering = ["-recorded_at"]

    def __str__(self):
        return f"Consent — {self.customer}"

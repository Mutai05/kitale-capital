"""
products/models.py
"""

from decimal import Decimal
from django.db import models
from django.utils.text import slugify


class ProductCategory(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=100, blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Product Category"
        verbose_name_plural = "Product Categories"
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Product(models.Model):
    """A financial product offered by Kitale Capital."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PENDING_REVIEW = "pending_review", "Pending Review"
        APPROVED = "approved", "Approved"
        PUBLISHED = "published", "Published"
        SUSPENDED = "suspended", "Suspended"
        ARCHIVED = "archived", "Archived"

    class InterestType(models.TextChoices):
        FLAT = "flat", "Flat Rate"
        REDUCING = "reducing", "Reducing Balance"
        FIXED_INSTALMENT = "fixed_instalment", "Fixed Instalment"
        INTEREST_ONLY = "interest_only", "Interest Only"
        BULLET = "bullet", "Bullet Repayment"

    class TermUnit(models.TextChoices):
        DAYS = "days", "Days"
        WEEKS = "weeks", "Weeks"
        MONTHS = "months", "Months"

    class CustomerType(models.TextChoices):
        INDIVIDUAL = "individual", "Individual"
        SALARIED = "salaried", "Salaried Employee"
        BUSINESS_OWNER = "business_owner", "Business Owner"
        BUSINESS = "business", "Business"
        PROPERTY_OWNER = "property_owner", "Property Owner"
        VEHICLE_OWNER = "vehicle_owner", "Vehicle Owner"
        FARMER = "farmer", "Farmer"
        ALL = "all", "All Customers"

    # Identity
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    code = models.CharField(max_length=50, unique=True)
    category = models.ForeignKey(
        ProductCategory, on_delete=models.PROTECT, related_name="products"
    )
    target_customer = models.CharField(
        max_length=50, choices=CustomerType.choices, default=CustomerType.ALL
    )

    # Content
    short_description = models.TextField(help_text="Used on product cards.")
    description = models.TextField(help_text="Full product description.")
    eligibility = models.TextField(blank=True)
    requirements = models.TextField(blank=True)
    benefits = models.TextField(blank=True)
    application_process = models.TextField(blank=True)

    # Financial parameters
    minimum_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0"))
    maximum_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0"))
    minimum_term = models.PositiveIntegerField(default=1)
    maximum_term = models.PositiveIntegerField(default=12)
    term_unit = models.CharField(max_length=10, choices=TermUnit.choices, default=TermUnit.MONTHS)

    # Calculator
    interest_type = models.CharField(
        max_length=30, choices=InterestType.choices, default=InterestType.FLAT
    )
    interest_rate = models.DecimalField(
        max_digits=7, decimal_places=4, default=Decimal("0"),
        help_text="Monthly interest rate as a percentage (e.g. 2.5 for 2.5%)."
    )
    calculator_enabled = models.BooleanField(default=True)

    # Media
    featured_image = models.ImageField(upload_to="products/", null=True, blank=True)
    icon = models.CharField(max_length=100, blank=True)

    # Display
    is_featured = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)

    # Status
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)

    # SEO
    meta_title = models.CharField(max_length=200, blank=True)
    meta_description = models.TextField(blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Product"
        verbose_name_plural = "Products"
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse("products:detail", kwargs={"slug": self.slug})

    @property
    def is_active(self):
        return self.status == self.Status.PUBLISHED


class ProductFee(models.Model):
    """A fee associated with a product."""

    class FeeType(models.TextChoices):
        FIXED = "fixed", "Fixed Amount"
        PERCENTAGE = "percentage", "Percentage of Principal"

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="fees")
    name = models.CharField(max_length=200)
    fee_type = models.CharField(max_length=20, choices=FeeType.choices, default=FeeType.FIXED)
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0"))
    is_upfront = models.BooleanField(default=True, help_text="Charged upfront vs. included in instalments.")
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Product Fee"
        verbose_name_plural = "Product Fees"

    def __str__(self):
        return f"{self.product.name} — {self.name}"


class ProductRequirement(models.Model):
    """A document or eligibility requirement for a product."""

    class RequirementType(models.TextChoices):
        DOCUMENT = "document", "Document"
        ELIGIBILITY = "eligibility", "Eligibility Criterion"

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="product_requirements")
    requirement_type = models.CharField(max_length=20, choices=RequirementType.choices)
    description = models.CharField(max_length=500)
    is_mandatory = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Product Requirement"
        verbose_name_plural = "Product Requirements"
        ordering = ["display_order"]

    def __str__(self):
        return f"{self.product.name} — {self.description[:60]}"

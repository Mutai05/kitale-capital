"""
applications/models.py
"""

from decimal import Decimal
from django.db import models
from django.utils import timezone


class LoanApplication(models.Model):
    """
    A loan application / lead enquiry submitted through any channel.

    In the initial release this is an enquiry record, not an approved
    credit facility. Full underwriting is a future phase.
    """

    class Status(models.TextChoices):
        NEW = "new", "New"
        CONTACT_PENDING = "contact_pending", "Contact Pending"
        CONTACTED = "contacted", "Contacted"
        DOCUMENTS_REQUESTED = "documents_requested", "Documents Requested"
        UNDER_REVIEW = "under_review", "Under Review"
        ASSESSMENT = "assessment", "Assessment"
        REFERRED = "referred", "Referred"
        APPROVED = "approved", "Approved"
        DECLINED = "declined", "Declined"
        WITHDRAWN = "withdrawn", "Withdrawn"
        CLOSED = "closed", "Closed"

    class Channel(models.TextChoices):
        WEBSITE = "website", "Website"
        PRODUCT_PAGE = "product_page", "Product Page"
        CALCULATOR = "calculator", "Calculator"
        CONTACT_PAGE = "contact_page", "Contact Page"
        BRANCH = "branch", "Branch Enquiry"
        STAFF = "staff", "Staff Assisted"
        WHATSAPP = "whatsapp", "WhatsApp"
        OTHER = "other", "Other"

    class CustomerType(models.TextChoices):
        SALARIED = "salaried", "Salaried Employee"
        BUSINESS_OWNER = "business_owner", "Business Owner"
        ASSET_BACKED = "asset_backed", "Asset-Backed"
        OTHER = "other", "Other"

    # Reference
    reference = models.CharField(max_length=30, unique=True, blank=True, db_index=True)
    submission_token = models.CharField(
        max_length=64,
        unique=True,
        blank=True,
        db_index=True,
        help_text="One-time browser submission identifier.",
    )

    # Customer
    customer = models.ForeignKey(
        "customers.Customer",
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="applications",
    )

    # Product
    product = models.ForeignKey(
        "products.Product",
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="applications",
    )

    # Application details
    requested_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0"))
    repayment_period = models.PositiveIntegerField(default=12, help_text="In months.")
    loan_purpose = models.CharField(max_length=500, blank=True)
    customer_type = models.CharField(
        max_length=30, choices=CustomerType.choices, default=CustomerType.SALARIED
    )

    # Applicant snapshot (captured at submission, independent of CRM record)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    county = models.CharField(max_length=100, blank=True)
    town = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)

    # Employment / Business (conditional)
    employer = models.CharField(max_length=200, blank=True)
    employment_type = models.CharField(max_length=100, blank=True)
    job_title = models.CharField(max_length=200, blank=True)
    monthly_income = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    employment_duration = models.CharField(max_length=100, blank=True)
    business_name = models.CharField(max_length=200, blank=True)
    business_type = models.CharField(max_length=100, blank=True)
    business_location = models.CharField(max_length=200, blank=True)
    years_in_operation = models.CharField(max_length=50, blank=True)
    estimated_revenue = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)

    # Asset-backed
    asset_type = models.CharField(max_length=200, blank=True)
    asset_description = models.TextField(blank=True)

    # Calculator snapshot
    estimated_instalment = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    calculation_reference = models.CharField(max_length=50, blank=True)

    # Branch
    preferred_branch = models.ForeignKey(
        "branches.Branch",
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="applications",
    )

    # Workflow
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.NEW)
    channel = models.CharField(max_length=30, choices=Channel.choices, default=Channel.WEBSITE)
    assigned_officer = models.ForeignKey(
        "accounts.User",
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="assigned_applications",
    )
    assigned_branch = models.ForeignKey(
        "branches.Branch",
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="assigned_applications",
    )

    # Consent
    privacy_acknowledged = models.BooleanField(default=False)
    contact_consent = models.BooleanField(default=False)
    marketing_consent = models.BooleanField(default=False)

    # Closing
    closing_reason = models.TextField(blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    closed_by = models.ForeignKey(
        "accounts.User",
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="closed_applications",
    )

    # Timestamps
    submitted_at = models.DateTimeField(default=timezone.now, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Duplicate tracking
    possible_duplicate_of = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="possible_duplicates",
    )

    class Meta:
        verbose_name = "Loan Application"
        verbose_name_plural = "Loan Applications"
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.reference} — {self.first_name} {self.last_name}"

    def get_full_name(self):
        return f"{self.first_name} {self.middle_name} {self.last_name}".replace("  ", " ").strip()

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse("administration:applications_detail", kwargs={"pk": self.pk})


class ApplicationDocument(models.Model):
    """A document uploaded as part of an application."""

    class VerificationStatus(models.TextChoices):
        PENDING = "pending", "Pending Review"
        VERIFIED = "verified", "Verified"
        REJECTED = "rejected", "Rejected"
        MORE_INFO = "more_info", "More Information Required"

    application = models.ForeignKey(LoanApplication, on_delete=models.CASCADE, related_name="documents")
    document_type = models.CharField(max_length=200)
    # Private storage — downloadable only through authenticated views
    file = models.FileField(
        upload_to="application_documents/",
        storage=None,  # overridden below to avoid import cycles
    )
    file_name = models.CharField(max_length=300)
    uploaded_by = models.ForeignKey(
        "accounts.User", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="uploaded_documents",
    )
    verification_status = models.CharField(
        max_length=20, choices=VerificationStatus.choices, default=VerificationStatus.PENDING
    )
    reviewer = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="reviewed_documents",
    )
    review_notes = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Application Document"
        verbose_name_plural = "Application Documents"
        ordering = ["uploaded_at"]

    def __str__(self):
        return f"{self.application.reference} — {self.document_type}"


# Bind private storage after class definition (avoids app-loading cycle)
from apps.core.storage import PrivateDocumentStorage  # noqa: E402

ApplicationDocument._meta.get_field("file").storage = PrivateDocumentStorage()


class ApplicationActivity(models.Model):
    """Audit trail of all activity on an application."""

    class ActivityType(models.TextChoices):
        SUBMITTED = "submitted", "Application Submitted"
        ASSIGNED = "assigned", "Application Assigned"
        STATUS_CHANGED = "status_changed", "Status Changed"
        CONTACTED = "contacted", "Customer Contacted"
        NOTE_ADDED = "note_added", "Note Added"
        DOCUMENT_ADDED = "document_added", "Document Added"
        DOCUMENT_REVIEWED = "document_reviewed", "Document Reviewed"
        FOLLOW_UP = "follow_up", "Follow-up Recorded"
        CLOSED = "closed", "Application Closed"

    application = models.ForeignKey(LoanApplication, on_delete=models.CASCADE, related_name="activities")
    activity_type = models.CharField(max_length=30, choices=ActivityType.choices)
    description = models.TextField()
    performed_by = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="application_activities",
    )
    previous_status = models.CharField(max_length=30, blank=True)
    new_status = models.CharField(max_length=30, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Application Activity"
        verbose_name_plural = "Application Activities"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.application.reference} — {self.get_activity_type_display()}"


class FollowUp(models.Model):
    """A follow-up interaction recorded against an application."""

    class Outcome(models.TextChoices):
        REACHED = "reached", "Customer Reached"
        NO_ANSWER = "no_answer", "No Answer"
        WRONG_NUMBER = "wrong_number", "Wrong Number"
        CALLBACK_REQUESTED = "callback_requested", "Callback Requested"
        MORE_INFO = "more_info", "Customer Requested More Information"
        DOCS_SUBMITTED = "docs_submitted", "Customer Submitted Documents"
        NOT_INTERESTED = "not_interested", "Customer Not Interested"
        WITHDRAWN = "withdrawn", "Customer Withdrew"

    application = models.ForeignKey(LoanApplication, on_delete=models.CASCADE, related_name="follow_ups")
    officer = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="follow_ups",
    )
    contact_method = models.CharField(max_length=50)
    outcome = models.CharField(max_length=30, choices=Outcome.choices)
    notes = models.TextField(blank=True)
    next_follow_up_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Follow-up"
        verbose_name_plural = "Follow-ups"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Follow-up on {self.application.reference} — {self.get_outcome_display()}"

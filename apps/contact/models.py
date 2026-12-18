"""contact/models.py"""

from django.db import models


class ContactEnquiry(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "New"
        ASSIGNED = "assigned", "Assigned"
        IN_PROGRESS = "in_progress", "In Progress"
        AWAITING_RESPONSE = "awaiting_response", "Awaiting Response"
        RESOLVED = "resolved", "Resolved"
        CLOSED = "closed", "Closed"

    class Category(models.TextChoices):
        GENERAL = "general", "General Enquiry"
        LOAN = "loan", "Loan Enquiry"
        EXISTING_CUSTOMER = "existing_customer", "Existing Customer"
        BRANCH = "branch", "Branch Enquiry"
        PARTNERSHIP = "partnership", "Partnership"
        COMPLAINT = "complaint", "Complaint"
        OTHER = "other", "Other"

    reference = models.CharField(max_length=30, unique=True, blank=True)
    full_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    category = models.CharField(max_length=30, choices=Category.choices, default=Category.GENERAL)
    subject = models.CharField(max_length=300)
    message = models.TextField()
    preferred_branch = models.ForeignKey(
        "branches.Branch", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="enquiries"
    )
    preferred_response = models.CharField(max_length=50, blank=True)
    privacy_acknowledged = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    assigned_to = models.ForeignKey(
        "accounts.User", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="contact_enquiries"
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Contact Enquiry"
        verbose_name_plural = "Contact Enquiries"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reference} — {self.full_name}"

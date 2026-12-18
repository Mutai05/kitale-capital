"""support/models.py"""

from django.db import models
from django.utils import timezone


class SupportTicket(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        ASSIGNED = "assigned", "Assigned"
        IN_PROGRESS = "in_progress", "In Progress"
        AWAITING_CUSTOMER = "awaiting_customer", "Awaiting Customer"
        ESCALATED = "escalated", "Escalated"
        RESOLVED = "resolved", "Resolved"
        CLOSED = "closed", "Closed"
        REOPENED = "reopened", "Reopened"

    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        URGENT = "urgent", "Urgent"

    class Category(models.TextChoices):
        APPLICATION_ENQUIRY = "application_enquiry", "Application Enquiry"
        APPLICATION_STATUS = "application_status", "Application Status"
        PRODUCT_INFO = "product_info", "Product Information"
        REPAYMENT = "repayment", "Repayment Enquiry"
        BRANCH = "branch", "Branch Assistance"
        TECHNICAL = "technical", "Technical Issue"
        COMPLAINT = "complaint", "Complaint"
        OTHER = "other", "Other"

    reference = models.CharField(max_length=30, unique=True, blank=True, db_index=True)
    customer = models.ForeignKey(
        "customers.Customer", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="tickets"
    )
    related_application = models.ForeignKey(
        "applications.LoanApplication", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="tickets"
    )

    # Submitter info
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    preferred_contact = models.CharField(max_length=50, blank=True)

    category = models.CharField(max_length=30, choices=Category.choices)
    subject = models.CharField(max_length=300)
    description = models.TextField()
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)

    assigned_officer = models.ForeignKey(
        "accounts.User", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="assigned_tickets"
    )
    branch = models.ForeignKey(
        "branches.Branch", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="tickets"
    )

    resolved_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Support Ticket"
        verbose_name_plural = "Support Tickets"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reference} — {self.subject[:60]}"


class SupportMessage(models.Model):
    """A message in a support ticket conversation."""

    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name="messages")
    author = models.ForeignKey(
        "accounts.User", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="support_messages"
    )
    # If author is None, it's a customer message
    is_customer_message = models.BooleanField(default=False)
    is_internal_note = models.BooleanField(default=False)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Support Message"
        verbose_name_plural = "Support Messages"
        ordering = ["created_at"]

    def __str__(self):
        kind = "Internal note" if self.is_internal_note else ("Customer" if self.is_customer_message else "Staff reply")
        return f"{self.ticket.reference} — {kind}"

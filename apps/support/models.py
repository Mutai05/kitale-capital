"""support/models.py"""

from django.db import models
from django.utils import timezone
from django.utils.functional import cached_property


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


class SupportSLA(models.Model):
    category = models.CharField(max_length=30, choices=SupportTicket.Category.choices)
    priority = models.CharField(max_length=10, choices=SupportTicket.Priority.choices)
    first_response_minutes = models.PositiveIntegerField(null=True, blank=True)
    resolution_hours = models.PositiveIntegerField(null=True, blank=True)
    escalation_hours = models.PositiveIntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["category", "priority"]
        constraints = [
            models.UniqueConstraint(fields=["category", "priority"], name="support_sla_cat_prio_uniq")
        ]

    def __str__(self):
        return f"{self.get_category_display()} — {self.get_priority_display()} SLA"


class FormalComplaint(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        INVESTIGATING = "investigating", "Investigating"
        ESCALATED = "escalated", "Escalated"
        RESOLVED = "resolved", "Resolved"
        CLOSED = "closed", "Closed"
        REOPENED = "reopened", "Reopened"

    class Category(models.TextChoices):
        SERVICE = "service", "Service Quality"
        APPLICATION = "application", "Application Handling"
        STAFF = "staff", "Staff Conduct"
        PRIVACY = "privacy", "Privacy or Data"
        COMMUNICATION = "communication", "Communication"
        OTHER = "other", "Other"

    ticket = models.OneToOneField(
        SupportTicket, on_delete=models.CASCADE, related_name="formal_complaint"
    )
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.OTHER)
    received_at = models.DateTimeField(default=timezone.now)
    responsible_department = models.CharField(max_length=120, blank=True)
    investigating_officer = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="investigated_complaints",
    )
    investigation_details = models.TextField(blank=True)
    resolution = models.TextField(blank=True)
    resolution_date = models.DateTimeField(null=True, blank=True)
    resolution_approved_by = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="approved_complaint_resolutions",
    )
    customer_notified_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    reopened_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-received_at"]

    def __str__(self):
        return f"Complaint — {self.ticket.reference}"

    @cached_property
    def sla_rule(self):
        return SupportSLA.objects.filter(
            category=self.ticket.category,
            priority=self.ticket.priority,
            is_active=True,
        ).first()

    @property
    def first_response_overdue(self):
        rule = self.sla_rule
        if (
            not rule
            or rule.first_response_minutes is None
            or self.status in {self.Status.RESOLVED, self.Status.CLOSED}
        ):
            return False
        responded = self.ticket.messages.filter(
            is_customer_message=False, is_internal_note=False
        ).exists()
        from datetime import timedelta
        return not responded and timezone.now() > self.received_at + timedelta(minutes=rule.first_response_minutes)

    @property
    def resolution_overdue(self):
        rule = self.sla_rule
        if not rule or rule.resolution_hours is None or self.status in {self.Status.RESOLVED, self.Status.CLOSED}:
            return False
        from datetime import timedelta
        return timezone.now() > self.received_at + timedelta(hours=rule.resolution_hours)

    @property
    def escalation_overdue(self):
        rule = self.sla_rule
        if (
            not rule
            or rule.escalation_hours is None
            or self.status in {self.Status.ESCALATED, self.Status.RESOLVED, self.Status.CLOSED}
        ):
            return False
        from datetime import timedelta
        return timezone.now() > self.received_at + timedelta(hours=rule.escalation_hours)


class ComplaintEscalation(models.Model):
    complaint = models.ForeignKey(
        FormalComplaint, on_delete=models.CASCADE, related_name="escalations"
    )
    from_department = models.CharField(max_length=120, blank=True)
    to_department = models.CharField(max_length=120)
    reason = models.TextField()
    escalated_by = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="complaint_escalations",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Escalation — {self.complaint.ticket.reference}"

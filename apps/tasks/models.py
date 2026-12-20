from django.db import models
from django.utils import timezone


class StaffTask(models.Model):
    class Type(models.TextChoices):
        CALL_CUSTOMER = "call_customer", "Call Customer"
        SEND_INFORMATION = "send_information", "Send Application Information"
        REQUEST_DOCUMENTS = "request_documents", "Request Documents"
        VERIFY_CONTACT = "verify_contact", "Verify Contact Details"
        FOLLOW_UP_DOCUMENTS = "follow_up_documents", "Follow Up on Documents"
        RESPOND_ENQUIRY = "respond_enquiry", "Respond to Enquiry"
        CUSTOMER_RESPONSE = "customer_response", "Respond to Support Request"
        REVIEW_APPLICATION = "review_application", "Review Application"
        FOLLOW_UP_COMPLAINT = "follow_up_complaint", "Follow Up Complaint"
        GENERAL = "general", "General Administrative Task"

    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        URGENT = "urgent", "Urgent"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        IN_PROGRESS = "in_progress", "In Progress"
        AWAITING_RESPONSE = "awaiting_response", "Awaiting Response"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    reference = models.CharField(max_length=30, unique=True, blank=True, db_index=True)
    source_key = models.CharField(max_length=100, unique=True, null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    task_type = models.CharField(max_length=30, choices=Type.choices, default=Type.GENERAL)
    customer = models.ForeignKey(
        "customers.Customer", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="staff_tasks",
    )
    application = models.ForeignKey(
        "applications.LoanApplication", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="staff_tasks",
    )
    enquiry = models.ForeignKey(
        "contact.ContactEnquiry", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="staff_tasks",
    )
    ticket = models.ForeignKey(
        "support.SupportTicket", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="staff_tasks",
    )
    branch = models.ForeignKey(
        "branches.Branch", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="staff_tasks",
    )
    assigned_to = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="staff_tasks",
    )
    created_by = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="created_staff_tasks",
    )
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    due_at = models.DateTimeField(null=True, blank=True, db_index=True)
    outcome = models.TextField(blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["due_at", "-created_at"]
        indexes = [
            models.Index(fields=["assigned_to", "status", "due_at"]),
            models.Index(fields=["branch", "status", "due_at"]),
        ]

    def __str__(self):
        return f"{self.reference} — {self.title}"

    @property
    def is_overdue(self):
        return bool(
            self.due_at
            and self.due_at < timezone.now()
            and self.status not in {self.Status.COMPLETED, self.Status.CANCELLED}
        )

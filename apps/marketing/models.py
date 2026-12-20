"""marketing/models.py"""

import uuid

from django.db import models
from django.utils import timezone


class Banner(models.Model):
    name = models.CharField(max_length=200)
    heading = models.CharField(max_length=300, blank=True)
    subheading = models.CharField(max_length=500, blank=True)
    desktop_image = models.ImageField(upload_to="banners/desktop/", null=True, blank=True)
    mobile_image = models.ImageField(upload_to="banners/mobile/", null=True, blank=True)
    cta_label = models.CharField(max_length=100, blank=True)
    cta_url = models.CharField(max_length=500, blank=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Banner"
        verbose_name_plural = "Banners"
        ordering = ["display_order"]

    def __str__(self):
        return self.name


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    unsubscribe_token = models.UUIDField(null=True, blank=True, unique=True, editable=False)
    unsubscribed_at = models.DateTimeField(null=True, blank=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Newsletter Subscriber"
        verbose_name_plural = "Newsletter Subscribers"
        ordering = ["-subscribed_at"]

    def __str__(self):
        return self.email

    def save(self, *args, **kwargs):
        if self.unsubscribe_token is None:
            self.unsubscribe_token = uuid.uuid4()
        super().save(*args, **kwargs)


class NewsletterBroadcast(models.Model):
    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        PARTIAL = "partial", "Completed with failures"
        FAILED = "failed", "Failed"

    subject = models.CharField(max_length=300)
    body = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.QUEUED)
    recipient_count = models.PositiveIntegerField(default=0)
    sent_count = models.PositiveIntegerField(default=0)
    failed_count = models.PositiveIntegerField(default=0)
    skipped_count = models.PositiveIntegerField(default=0)
    created_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="newsletter_broadcasts",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.subject} ({self.get_status_display()})"


class NewsletterBroadcastRecipient(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"
        SKIPPED = "skipped", "Skipped"

    broadcast = models.ForeignKey(
        NewsletterBroadcast,
        on_delete=models.CASCADE,
        related_name="recipients",
    )
    email = models.EmailField()
    name = models.CharField(max_length=200, blank=True)
    unsubscribe_token = models.UUIDField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    attempt_count = models.PositiveIntegerField(default=0)
    last_error = models.TextField(blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["broadcast", "email"],
                name="newsletter_broadcast_email_unique",
            )
        ]
        ordering = ["pk"]

    def __str__(self):
        return f"{self.email} — {self.get_status_display()}"


class Campaign(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PENDING_REVIEW = "pending_review", "Pending Review"
        REJECTED = "rejected", "Returned for Revision"
        APPROVED = "approved", "Approved"
        PUBLISHED = "published", "Published"
        ENDED = "ended", "Ended"
        ARCHIVED = "archived", "Archived"

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    product = models.ForeignKey(
        "products.Product", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="marketing_campaigns",
    )
    image = models.ImageField(upload_to="campaigns/", null=True, blank=True)
    promotional_copy = models.TextField()
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    landing_page = models.CharField(max_length=500)
    cta_label = models.CharField(max_length=100)
    target_audience = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    created_by = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="created_campaigns",
    )
    reviewed_by = models.ForeignKey(
        "accounts.User", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="reviewed_campaigns",
    )
    review_notes = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    @property
    def is_current(self):
        now = timezone.now()
        return (
            self.status == self.Status.PUBLISHED
            and self.start_at <= now < self.end_at
        )


class Testimonial(models.Model):
    name = models.CharField(max_length=200)
    title = models.CharField(max_length=200, blank=True)
    content = models.TextField()
    photo = models.ImageField(upload_to="testimonials/", null=True, blank=True)
    product = models.ForeignKey(
        "products.Product", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="testimonials"
    )
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    consent_confirmed = models.BooleanField(default=False)
    consent_confirmed_at = models.DateTimeField(null=True, blank=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Testimonial"
        verbose_name_plural = "Testimonials"
        ordering = ["display_order"]

    def __str__(self):
        return f"{self.name} — {self.title}"

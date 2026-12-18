"""
branches/models.py
"""

from django.db import models
from django.utils.text import slugify


class Branch(models.Model):
    """A physical Kitale Capital branch office."""

    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    slug = models.SlugField(max_length=200, unique=True, blank=True)

    # Location
    county = models.CharField(max_length=100)
    town = models.CharField(max_length=100)
    physical_address = models.TextField()
    postal_address = models.CharField(max_length=200, blank=True)

    # Contact
    telephone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)

    # Maps
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)

    # Media
    featured_image = models.ImageField(upload_to="branches/", null=True, blank=True)
    description = models.TextField(blank=True)

    # Status
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Branch"
        verbose_name_plural = "Branches"
        ordering = ["county", "town", "name"]

    def __str__(self):
        return f"{self.name} — {self.town}, {self.county}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse("branches:detail", kwargs={"slug": self.slug})

    @property
    def maps_link(self):
        if self.latitude and self.longitude:
            return f"https://www.google.com/maps?q={self.latitude},{self.longitude}"
        return None


class BranchOperatingHour(models.Model):
    """Operating hours for a branch."""

    DAY_CHOICES = [
        (0, "Monday"),
        (1, "Tuesday"),
        (2, "Wednesday"),
        (3, "Thursday"),
        (4, "Friday"),
        (5, "Saturday"),
        (6, "Sunday"),
    ]

    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name="operating_hours")
    day_of_week = models.PositiveSmallIntegerField(choices=DAY_CHOICES)
    opening_time = models.TimeField(null=True, blank=True)
    closing_time = models.TimeField(null=True, blank=True)
    is_closed = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Operating Hour"
        verbose_name_plural = "Operating Hours"
        ordering = ["branch", "day_of_week"]
        unique_together = [["branch", "day_of_week"]]

    def __str__(self):
        day = dict(self.DAY_CHOICES).get(self.day_of_week, "")
        if self.is_closed:
            return f"{self.branch.name} — {day}: Closed"
        return f"{self.branch.name} — {day}: {self.opening_time} – {self.closing_time}"

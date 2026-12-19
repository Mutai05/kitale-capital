"""seo/models.py — URL redirect rules managed from the CMS."""

from django.db import models


class Redirect(models.Model):
    """A custom HTTP redirect rule."""

    class RedirectType(models.TextChoices):
        PERMANENT = "301", "301 Permanent"
        TEMPORARY = "302", "302 Temporary"

    from_path = models.CharField(
        max_length=500,
        unique=True,
        help_text="The old URL path, e.g. /old-page/ — must start with /",
    )
    to_path = models.CharField(
        max_length=500,
        help_text="Destination path or full URL, e.g. /new-page/ or https://example.com/",
    )
    redirect_type = models.CharField(
        max_length=3,
        choices=RedirectType.choices,
        default=RedirectType.PERMANENT,
    )
    is_active = models.BooleanField(default=True)
    note = models.CharField(max_length=300, blank=True, help_text="Internal reason for this redirect.")
    hits = models.PositiveIntegerField(default=0, help_text="Number of times this redirect has been used.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Redirect"
        verbose_name_plural = "Redirects"
        ordering = ["from_path"]

    def __str__(self):
        return f"{self.from_path} → {self.to_path} ({self.redirect_type})"

    def clean(self):
        from django.core.exceptions import ValidationError
        if not self.from_path.startswith("/"):
            raise ValidationError({"from_path": "Path must start with /"})
        if self.from_path == self.to_path:
            raise ValidationError("Source and destination paths must differ.")

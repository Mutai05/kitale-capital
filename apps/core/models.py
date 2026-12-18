"""
core/models.py — Site-wide settings and navigation management.
"""

from django.db import models


class SiteSettings(models.Model):
    """Singleton model for global site configuration."""

    site_name = models.CharField(max_length=200, default="Kitale Capital")
    tagline = models.CharField(max_length=300, blank=True)
    support_phone = models.CharField(max_length=50, blank=True)
    support_email = models.EmailField(blank=True)
    head_office_address = models.TextField(blank=True)
    working_hours = models.CharField(max_length=200, blank=True)

    # Social media
    facebook_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    whatsapp_number = models.CharField(max_length=50, blank=True)

    # Branding
    logo = models.ImageField(upload_to="branding/", null=True, blank=True)
    logo_white = models.ImageField(upload_to="branding/", null=True, blank=True)
    favicon = models.ImageField(upload_to="branding/", null=True, blank=True)

    # SEO defaults
    default_meta_title = models.CharField(max_length=200, blank=True)
    default_meta_description = models.TextField(blank=True)
    google_analytics_id = models.CharField(max_length=50, blank=True)

    # Cookie notice
    cookie_notice_enabled = models.BooleanField(default=True)
    cookie_notice_text = models.TextField(blank=True)

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return "Site Settings"

    def save(self, *args, **kwargs):
        # Enforce singleton
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class HomepageSection(models.Model):
    """A manageable homepage block: heading, copy, and CTA."""

    KEY_CHOICES = [
        ("hero", "Hero"),
        ("featured_products", "Featured Products"),
        ("about", "Company Introduction"),
        ("why_us", "Why Choose Us"),
        ("how_it_works", "How It Works"),
        ("calculator", "Calculator"),
        ("branches", "Branches"),
        ("testimonials", "Testimonials"),
        ("resources", "Financial Education"),
        ("faqs", "FAQs"),
        ("final_cta", "Final CTA"),
    ]

    key = models.CharField(max_length=40, unique=True, choices=KEY_CHOICES)
    heading = models.CharField(max_length=300, blank=True)
    subheading = models.CharField(max_length=500, blank=True)
    body = models.TextField(blank=True)
    cta_label = models.CharField(max_length=100, blank=True)
    cta_url = models.CharField(max_length=500, blank=True)
    is_enabled = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Homepage Section"
        verbose_name_plural = "Homepage Sections"
        ordering = ["display_order", "key"]

    def __str__(self):
        return self.get_key_display()


class NavigationMenu(models.Model):
    """Named navigation menus (main, footer, etc.)."""

    class Location(models.TextChoices):
        MAIN = "main", "Main Navigation"
        FOOTER_PRIMARY = "footer_primary", "Footer Primary"
        FOOTER_SECONDARY = "footer_secondary", "Footer Secondary"
        MOBILE = "mobile", "Mobile Navigation"

    name = models.CharField(max_length=100)
    location = models.CharField(max_length=50, choices=Location.choices, unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Navigation Menu"
        verbose_name_plural = "Navigation Menus"

    def __str__(self):
        return self.name


class NavigationItem(models.Model):
    """An item within a navigation menu, supporting one level of nesting."""

    menu = models.ForeignKey(NavigationMenu, on_delete=models.CASCADE, related_name="items")
    parent = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.CASCADE, related_name="children"
    )
    label = models.CharField(max_length=100)
    url = models.CharField(max_length=500, blank=True)
    css_class = models.CharField(max_length=100, blank=True)
    open_in_new_tab = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    desktop_visible = models.BooleanField(default=True)
    mobile_visible = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Navigation Item"
        verbose_name_plural = "Navigation Items"
        ordering = ["menu", "parent__id", "display_order"]

    def __str__(self):
        return f"{self.menu.name} — {self.label}"

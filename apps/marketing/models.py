"""marketing/models.py"""

from django.db import models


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
    subscribed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Newsletter Subscriber"
        verbose_name_plural = "Newsletter Subscribers"
        ordering = ["-subscribed_at"]

    def __str__(self):
        return self.email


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
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Testimonial"
        verbose_name_plural = "Testimonials"
        ordering = ["display_order"]

    def __str__(self):
        return f"{self.name} — {self.title}"

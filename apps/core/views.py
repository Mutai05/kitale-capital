"""core/views.py — Homepage and shared public views."""

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.utils import timezone
from django.urls import reverse
from django.views.generic import TemplateView

from apps.products.models import Product, ProductCategory
from apps.branches.models import Branch
from apps.blog.models import Article
from apps.faqs.models import FAQ
from apps.marketing.models import Banner, Campaign, Testimonial
from apps.pages.models import Page


class HomepageView(TemplateView):
    template_name = "public/home/index.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        featured_products = Product.objects.filter(
            status=Product.Status.PUBLISHED, is_featured=True
        ).select_related("category").order_by("display_order")[:6]
        if not featured_products.exists():
            featured_products = Product.objects.filter(
                status=Product.Status.PUBLISHED
            ).select_related("category").order_by("display_order", "name")[:6]
        ctx["featured_products"] = featured_products
        ctx["product_categories"] = ProductCategory.objects.filter(
            is_active=True,
            products__status=Product.Status.PUBLISHED,
        ).distinct().order_by("display_order")
        ctx["featured_branches"] = Branch.objects.filter(
            is_active=True, is_featured=True
        ).order_by("display_order")[:4]
        ctx["latest_articles"] = Article.objects.filter(
            status=Article.Status.PUBLISHED
        ).order_by("-published_at")[:3]
        ctx["featured_faqs"] = FAQ.objects.filter(
            is_featured=True, is_published=True
        ).select_related("category")[:6]
        now = timezone.now()
        ctx["active_banners"] = Banner.objects.filter(
            is_active=True,
        ).filter(
            Q(start_date__isnull=True) | Q(start_date__lte=now),
            Q(end_date__isnull=True) | Q(end_date__gt=now),
        ).order_by("display_order")[:4]
        ctx["featured_testimonials"] = Testimonial.objects.filter(
            is_active=True,
            is_featured=True,
            consent_confirmed=True,
        ).select_related("product").order_by("display_order")[:3]
        ctx["campaigns"] = Campaign.objects.filter(
            status=Campaign.Status.PUBLISHED,
            start_at__lte=now,
            end_at__gt=now,
        ).select_related("product").order_by("end_at")[:3]
        return ctx


class AboutView(TemplateView):
    template_name = "public/pages/about.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page"] = Page.objects.filter(slug="about", status=Page.Status.PUBLISHED).first()
        return ctx


class CSRView(TemplateView):
    template_name = "public/pages/csr.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page"] = Page.objects.filter(slug="corporate-responsibility", status=Page.Status.PUBLISHED).first()
        ctx["articles"] = Article.objects.filter(
            status=Article.Status.PUBLISHED,
            category__slug="company-announcements"
        ).order_by("-published_at")[:6]
        return ctx


class HowToApplyView(TemplateView):
    template_name = "public/pages/how_to_apply.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["products"] = Product.objects.filter(
            status=Product.Status.PUBLISHED
        ).select_related("category").order_by("display_order")[:8]
        return ctx


def newsletter_subscribe(request):
    """Subscribe a visitor via HTMX or a standard form submission."""
    if request.method != "POST":
        return HttpResponse(status=405)

    from apps.core.ratelimit import rate_limit

    def feedback(message, success):
        if request.headers.get("HX-Request") == "true":
            css_class = "alert-success" if success else "alert-error"
            role = "status" if success else "alert"
            return HttpResponse(
                f'<div class="{css_class} text-xs p-2 rounded" role="{role}">{message}</div>'
            )
        if success:
            messages.success(request, message)
        else:
            messages.error(request, message)
        return redirect(f"{reverse('core:home')}#newsletter")

    if rate_limit(request, "newsletter", limit=3, window=300):
        return feedback("Please wait before trying to subscribe again.", False)

    email = request.POST.get("email", "").strip().lower()
    name = request.POST.get("name", "").strip()
    if len(email) > 254:
        return feedback("Please enter a valid email address.", False)
    try:
        validate_email(email)
    except ValidationError:
        return feedback("Please enter a valid email address.", False)

    from apps.marketing.models import NewsletterSubscriber

    subscriber, created = NewsletterSubscriber.objects.get_or_create(
        email=email, defaults={"name": name}
    )
    if created:
        msg = "Thank you for subscribing!"
    elif not subscriber.is_active:
        subscriber.is_active = True
        subscriber.unsubscribed_at = None
        if name:
            subscriber.name = name
        subscriber.save(update_fields=["is_active", "unsubscribed_at", "name"])
        msg = "You are subscribed again."
    else:
        msg = "You are already subscribed."
    return feedback(msg, True)

"""core/views.py — Homepage and shared public views."""

from django.shortcuts import render, redirect
from django.views.generic import TemplateView

from apps.products.models import Product, ProductCategory
from apps.branches.models import Branch
from apps.blog.models import Article
from apps.faqs.models import FAQ
from apps.marketing.models import Banner, Testimonial
from apps.pages.models import Page


class HomepageView(TemplateView):
    template_name = "public/home/index.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["featured_products"] = Product.objects.filter(
            status=Product.Status.PUBLISHED, is_featured=True
        ).select_related("category").order_by("display_order")[:6]
        ctx["product_categories"] = ProductCategory.objects.filter(is_active=True).order_by("display_order")
        ctx["featured_branches"] = Branch.objects.filter(
            is_active=True, is_featured=True
        ).order_by("display_order")[:4]
        ctx["latest_articles"] = Article.objects.filter(
            status=Article.Status.PUBLISHED
        ).order_by("-published_at")[:3]
        ctx["featured_faqs"] = FAQ.objects.filter(
            is_featured=True, is_published=True
        ).select_related("category")[:6]
        ctx["testimonials"] = Testimonial.objects.filter(
            is_active=True, is_featured=True
        ).order_by("display_order")[:4]
        ctx["hero_banners"] = Banner.objects.filter(is_active=True).order_by("display_order")[:3]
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
    """HTMX endpoint for newsletter sign-ups."""
    if request.method != "POST":
        from django.http import HttpResponse
        return HttpResponse(status=405)
    from apps.core.ratelimit import rate_limit, rate_limit_response
    if rate_limit(request, "newsletter", limit=3, window=300):
        return rate_limit_response("the newsletter form")
    email = request.POST.get("email", "").strip().lower()
    name = request.POST.get("name", "").strip()
    if not email or "@" not in email:
        from django.http import HttpResponse
        return HttpResponse('<div class="alert-error text-xs p-2 rounded">Please enter a valid email address.</div>')
    from apps.marketing.models import NewsletterSubscriber
    _, created = NewsletterSubscriber.objects.get_or_create(
        email=email, defaults={"name": name}
    )
    msg = "Thank you for subscribing!" if created else "You are already subscribed."
    from django.http import HttpResponse
    return HttpResponse(f'<div class="alert-success text-xs p-2 rounded">{msg}</div>')

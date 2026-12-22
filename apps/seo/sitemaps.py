"""
seo/sitemaps.py — XML sitemap definitions for the public website.
"""

from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.products.models import Product
from apps.branches.models import Branch
from apps.blog.models import Article
from apps.faqs.models import FAQ, FAQCategory
from apps.pages.models import HIDDEN_PUBLIC_PAGE_SLUGS, Page


class StaticViewSitemap(Sitemap):
    """Fixed public pages that are always present."""
    priority = 0.8
    changefreq = "weekly"

    def items(self):
        return [
            "core:home",
            "core:about",
            "core:how_to_apply",
            "products:list",
            "products:pricing",
            "calculators:calculator",
            "branches:list",
            "contact:contact",
            "support:support",
            "faqs:list",
            "blog:list",
            "marketing:testimonials",
        ]

    def location(self, item):
        return reverse(item)

class ProductSitemap(Sitemap):
    priority = 0.9
    changefreq = "weekly"

    def items(self):
        return Product.objects.filter(status=Product.Status.PUBLISHED)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()


class BranchSitemap(Sitemap):
    priority = 0.6
    changefreq = "monthly"

    def items(self):
        return Branch.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()


class ArticleSitemap(Sitemap):
    priority = 0.7
    changefreq = "weekly"

    def items(self):
        return Article.objects.filter(status=Article.Status.PUBLISHED)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()


class PageSitemap(Sitemap):
    priority = 0.5
    changefreq = "monthly"

    def items(self):
        return Page.objects.filter(status=Page.Status.PUBLISHED).exclude(
            slug__in=HIDDEN_PUBLIC_PAGE_SLUGS
        )

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()


class FAQSitemap(Sitemap):
    priority = 0.4
    changefreq = "monthly"

    def items(self):
        return FAQCategory.objects.filter(is_active=True)

    def location(self, obj):
        return f"{reverse('faqs:list')}?category={obj.slug}"


sitemaps = {
    "static": StaticViewSitemap,
    "products": ProductSitemap,
    "branches": BranchSitemap,
    "articles": ArticleSitemap,
    "pages": PageSitemap,
    "faqs": FAQSitemap,
}

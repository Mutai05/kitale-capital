"""
Kitale Capital — Root URL Configuration
"""

from django.contrib import admin
from django.contrib.sitemaps.views import sitemap as sitemap_view
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from apps.seo.sitemaps import sitemaps as KC_SITEMAPS
from apps.seo.views import RobotsTxtView

urlpatterns = [
    # Django admin (superuser technical access only)
    path("django-admin/", admin.site.urls),

    # ── SEO ──────────────────────────────────────────────────────────────────
    path("robots.txt", RobotsTxtView.as_view(), name="robots_txt"),
    path("sitemap.xml", sitemap_view, {"sitemaps": KC_SITEMAPS}, name="django.contrib.sitemaps.views.sitemap"),

    # ── Dashboards (must come before pages catch-all) ────────────────────────
    path("cms/", include("apps.cms_app.urls", namespace="cms")),
    path("administration/", include("apps.accounts.urls", namespace="administration")),
    path("administration/reports/", include("apps.reports.urls")),

    # ── Core public routes ───────────────────────────────────────────────────
    path("", include("apps.core.urls", namespace="core")),
    path("loans/", include("apps.products.urls", namespace="products")),
    path("loan-calculator/", include("apps.calculators.urls", namespace="calculators")),
    path("apply/", include("apps.applications.urls", namespace="applications")),
    path("branches/", include("apps.branches.urls", namespace="branches")),
    path("contact/", include("apps.contact.urls", namespace="contact")),
    path("support/", include("apps.support.urls", namespace="support")),
    path("faqs/", include("apps.faqs.urls", namespace="faqs")),
    path("resources/", include("apps.blog.urls", namespace="blog")),

    # Customer Portal
    path("portal/", include("apps.portal.urls", namespace="portal")),
    path("testimonials/", include("apps.marketing.urls", namespace="marketing")),

    # CMS-managed pages (catch-all — must be last)
    path("", include("apps.pages.urls", namespace="pages")),
]

# Serve media and static files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

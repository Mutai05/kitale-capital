"""
core/context_processors.py

Inject site-wide data into every template context.
Navigation items are database-driven when a NavigationMenu exists and fall
back to sensible defaults so the site never loses its header.
"""

from django.conf import settings
from django.db.models import Prefetch

from .models import NavigationItem, NavigationMenu, SiteSettings

REMOVED_PUBLIC_PATHS = {"/corporate-responsibility/", "/campaigns/"}

DEFAULT_MAIN_NAV = [
    {"label": "Home", "url": "/"},
    {
        "label": "About",
        "url": "/about/",
        "children": [
            {"label": "Our story", "url": "/about/"},
            {"label": "Customer stories", "url": "/testimonials/"},
        ],
    },
    {
        "label": "Financing",
        "url": "/loans/",
        "children": [
            {"label": "Loan products", "url": "/loans/"},
            {"label": "Pricing and fees", "url": "/loans/pricing/"},
            {"label": "Repayment calculator", "url": "/loan-calculator/"},
            {"label": "How to apply", "url": "/how-to-apply/"},
        ],
    },
    {
        "label": "Resources",
        "url": "/resources/",
        "children": [
            {"label": "Financial guides", "url": "/resources/"},
            {"label": "Frequently asked questions", "url": "/faqs/"},
        ],
    },
    {"label": "Branches", "url": "/branches/"},
    {
        "label": "Support",
        "url": "/support/",
        "children": [
            {"label": "Customer support", "url": "/support/"},
            {"label": "Contact us", "url": "/contact/"},
            {"label": "Formal complaint", "url": "/support/complaint/"},
        ],
    },
]

DEFAULT_FOOTER_NAV = [
    {"label": "Loan Products", "url": "/loans/"},
    {"label": "Repayment Calculator", "url": "/loan-calculator/"},
    {"label": "Branches", "url": "/branches/"},
    {"label": "Financial Resources", "url": "/resources/"},
    {"label": "Customer Stories", "url": "/testimonials/"},
    {"label": "FAQs", "url": "/faqs/"},
]


def site_settings(request):
    """Make SiteSettings available in all templates as `site`."""
    return {
        "site": SiteSettings.get(),
        "canonical_base_url": settings.SITE_URL.rstrip("/"),
        "development_preview": settings.DEBUG,
    }


def _homepage_sections():
    """Return enabled homepage sections as a dict keyed by section key."""
    from .models import HomepageSection
    return {
        s.key: s
        for s in HomepageSection.objects.order_by("display_order")
    }


def _menu_items(menu, visibility="desktop_visible"):
    if not menu:
        return []

    child_queryset = NavigationItem.objects.filter(
        is_active=True,
        **{visibility: True},
    ).order_by("display_order")
    items = []
    for item in menu.items.filter(
        parent__isnull=True,
        is_active=True,
        **{visibility: True},
    ).order_by("display_order").prefetch_related(
        Prefetch("children", queryset=child_queryset, to_attr="visible_children")
    ):
        if (item.url or "/") in REMOVED_PUBLIC_PATHS:
            continue
        entry = {
            "label": item.label,
            "url": item.url or "/",
            "open_in_new_tab": item.open_in_new_tab,
        }
        child_items = [
            {
                "label": child.label,
                "url": child.url or "/",
                "open_in_new_tab": child.open_in_new_tab,
            }
            for child in item.visible_children
            if (child.url or "/") not in REMOVED_PUBLIC_PATHS
        ]
        if child_items:
            entry["children"] = child_items
        items.append(entry)
    return items


def navigation(request):
    """Main + footer navigation, database-driven with static fallbacks."""
    try:
        main_menu = NavigationMenu.objects.select_related().get(
            location=NavigationMenu.Location.MAIN, is_active=True
        )
    except NavigationMenu.DoesNotExist:
        main_menu = None

    try:
        footer_menu = NavigationMenu.objects.get(
            location=NavigationMenu.Location.FOOTER_PRIMARY, is_active=True
        )
    except NavigationMenu.DoesNotExist:
        footer_menu = None

    try:
        mobile_menu = NavigationMenu.objects.get(
            location=NavigationMenu.Location.MOBILE,
            is_active=True,
        )
    except NavigationMenu.DoesNotExist:
        mobile_menu = main_menu

    try:
        footer_secondary_menu = NavigationMenu.objects.get(
            location=NavigationMenu.Location.FOOTER_SECONDARY,
            is_active=True,
        )
    except NavigationMenu.DoesNotExist:
        footer_secondary_menu = None

    nav_items = _menu_items(main_menu) if main_menu else DEFAULT_MAIN_NAV
    mobile_nav_items = (
        _menu_items(mobile_menu, visibility="mobile_visible")
        if mobile_menu else DEFAULT_MAIN_NAV
    )
    footer_items = _menu_items(footer_menu) if footer_menu else DEFAULT_FOOTER_NAV
    footer_secondary_items = _menu_items(footer_secondary_menu) if footer_secondary_menu else []

    return {
        "main_menu": main_menu,
        "footer_menu": footer_menu,
        "footer_secondary_menu": footer_secondary_menu,
        "nav_items": nav_items,
        "mobile_nav_items": mobile_nav_items,
        "footer_items": footer_items,
        "footer_secondary_items": footer_secondary_items,
        "product_categories": _product_categories(),
        "homepage_sections": _homepage_sections(),
    }


def _product_categories():
    from apps.products.models import Product, ProductCategory
    return list(
        ProductCategory.objects.filter(
            is_active=True,
            products__status=Product.Status.PUBLISHED,
        )
        .distinct()
        .order_by("display_order", "name")
        .values("name", "slug")
    )

"""
core/context_processors.py

Inject site-wide data into every template context.
Navigation items are database-driven when a NavigationMenu exists and fall
back to sensible defaults so the site never loses its header.
"""

from .models import SiteSettings, NavigationMenu

DEFAULT_MAIN_NAV = [
    {"label": "Home", "url": "/"},
    {"label": "About Us", "url": "/about/"},
    {"label": "Loan Products", "url": "/loans/", "dropdown": True},
    {"label": "Calculator", "url": "/loan-calculator/"},
    {"label": "Branches", "url": "/branches/"},
    {"label": "Resources", "url": "/resources/"},
    {"label": "Contact Us", "url": "/contact/"},
]

DEFAULT_FOOTER_NAV = [
    {"label": "About Us", "url": "/about/"},
    {"label": "Loan Products", "url": "/loans/"},
    {"label": "Branches", "url": "/branches/"},
    {"label": "FAQs", "url": "/faqs/"},
    {"label": "Contact Us", "url": "/contact/"},
    {"label": "Privacy Policy", "url": "/privacy-policy/"},
    {"label": "Terms & Conditions", "url": "/terms-and-conditions/"},
]


def site_settings(request):
    """Make SiteSettings available in all templates as `site`."""
    return {"site": SiteSettings.get()}


def _homepage_sections():
    """Return enabled homepage sections as a dict keyed by section key."""
    from .models import HomepageSection
    return {
        s.key: s
        for s in HomepageSection.objects.filter(is_enabled=True).order_by("display_order")
    }


def _menu_items(menu):
    if not menu:
        return []
    items = []
    for item in menu.items.filter(parent__isnull=True, is_active=True).order_by("display_order"):
        if not item.desktop_visible:
            continue
        entry = {"label": item.label, "url": item.url or "/"}
        children = list(
            item.children.filter(is_active=True).order_by("display_order").values("label", "url")
        )
        if children:
            entry["children"] = children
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

    nav_items = _menu_items(main_menu) or DEFAULT_MAIN_NAV
    footer_items = _menu_items(footer_menu) or DEFAULT_FOOTER_NAV

    return {
        "main_menu": main_menu,
        "footer_menu": footer_menu,
        "nav_items": nav_items,
        "footer_items": footer_items,
        "product_categories": _product_categories(),
        "homepage_sections": _homepage_sections(),
    }


def _product_categories():
    from apps.products.models import ProductCategory
    return list(
        ProductCategory.objects.filter(is_active=True).order_by("display_order").values("name", "slug")
    )

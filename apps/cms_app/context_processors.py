def cms_navigation(request):
    match = getattr(request, "resolver_match", None)
    if not match or match.namespace != "cms":
        return {}

    user = request.user
    if not user.is_authenticated or not getattr(user, "is_cms_user", False):
        return {}

    from .views import (
        MEDIA_MANAGER_ROLES,
        MARKETING_MANAGER_ROLES,
        PAGE_EDITOR_ROLES,
        PAGE_PUBLISHER_ROLES,
        SEO_MANAGER_ROLES,
        SITE_CONFIGURATION_ROLES,
        _can_edit_pages,
        _can_publish_pages,
        _can_review_content,
    )

    return {
        "cms_nav": {
            "pages": True,
            "articles": True,
            "homepage": user.is_superuser or user.role in SITE_CONFIGURATION_ROLES,
            "banners": user.is_superuser or user.role in MEDIA_MANAGER_ROLES,
            "faqs": user.is_superuser or user.role in (PAGE_EDITOR_ROLES | PAGE_PUBLISHER_ROLES),
            "testimonials": user.is_superuser or user.role in MEDIA_MANAGER_ROLES,
            "newsletter": user.is_superuser or user.role in MARKETING_MANAGER_ROLES,
            "navigation": user.is_superuser or user.role in SITE_CONFIGURATION_ROLES,
            "redirects": user.is_superuser or user.role in SEO_MANAGER_ROLES,
            "can_create_articles": _can_edit_pages(user),
            "can_manage_pages": (
                _can_edit_pages(user)
                or _can_publish_pages(user)
                or _can_review_content(user)
            ),
        }
    }

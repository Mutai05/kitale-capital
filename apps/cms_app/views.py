"""
cms_app/views.py — CMS dashboard views.

CMS users manage website content only. They never see customer records,
loan applications, or internal CRM data.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden, HttpResponseNotAllowed
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone
from urllib.parse import urlsplit

from apps.accounts.models import User
from apps.pages.models import Page
from apps.pages.forms import PageForm
from apps.blog.models import Article, ArticleCategory
from apps.blog.forms import ArticleForm
from apps.core.forms import NavigationItemForm
from apps.faqs.forms import FAQForm
from apps.marketing.models import (
    Banner,
    NewsletterBroadcast,
    NewsletterBroadcastRecipient,
    NewsletterSubscriber,
    Testimonial,
)
from apps.marketing.forms import BannerForm, TestimonialForm
from apps.audit.services import log_action
from apps.audit.models import AuditLog


PAGE_EDITOR_ROLES = {
    User.Role.CMS_ADMIN,
    User.Role.WEBSITE_MANAGER,
    User.Role.CONTENT_EDITOR,
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
}
PAGE_PUBLISHER_ROLES = {
    User.Role.CMS_ADMIN,
    User.Role.WEBSITE_MANAGER,
    User.Role.PUBLISHER,
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
}
PAGE_REVIEW_ROLES = PAGE_PUBLISHER_ROLES | {User.Role.CONTENT_REVIEWER}
SITE_CONFIGURATION_ROLES = {
    User.Role.CMS_ADMIN,
    User.Role.WEBSITE_MANAGER,
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
}
SEO_MANAGER_ROLES = {
    User.Role.CMS_ADMIN,
    User.Role.SEO_MANAGER,
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
}
MEDIA_MANAGER_ROLES = {
    User.Role.CMS_ADMIN,
    User.Role.MEDIA_MANAGER,
    User.Role.MARKETING_MANAGER,
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
}
MARKETING_MANAGER_ROLES = {
    User.Role.CMS_ADMIN,
    User.Role.MARKETING_MANAGER,
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
}
CMS_REVIEW_ROLES = {
    User.Role.CMS_ADMIN,
    User.Role.CONTENT_REVIEWER,
    User.Role.PUBLISHER,
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
}


def _require_roles(request, roles):
    if request.user.role not in roles and not request.user.is_superuser:
        return HttpResponseForbidden("You do not have permission to perform this CMS action.")
    return None


def _can_review_content(user):
    return user.is_superuser or user.role in CMS_REVIEW_ROLES


def _is_safe_http_url(value):
    parts = urlsplit(value)
    return parts.scheme in {"http", "https"} and bool(parts.netloc) and not parts.username


def _is_safe_site_link(value):
    if not value:
        return True
    return (
        value.startswith("/") and not value.startswith("//") and "\\" not in value
    ) or _is_safe_http_url(value)


def _csv_safe(value):
    if isinstance(value, str) and value.lstrip(" \t\r\n").startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def _require_cms(request):
    """Return None if the user may use the CMS, else a redirect response."""
    if not request.user.is_authenticated or not getattr(request.user, "is_cms_user", False):
        return redirect("cms:login")
    return None


def _can_edit_pages(user):
    return user.is_superuser or user.role in PAGE_EDITOR_ROLES


def _can_publish_pages(user):
    return user.is_superuser or user.role in PAGE_PUBLISHER_ROLES


def cms_login(request):
    if request.user.is_authenticated and getattr(request.user, "is_cms_user", False):
        return redirect("cms:dashboard")
    if request.method == "POST":
        from apps.core.ratelimit import rate_limit
        if rate_limit(request, "cms_login", limit=10, window=300):
            messages.error(request, "Too many login attempts. Please wait 5 minutes before trying again.")
            return render(request, "cms/login.html")
        email = request.POST.get("email")
        password = request.POST.get("password")
        user = authenticate(request, email=email, password=password)
        if user and getattr(user, "is_cms_user", False):
            if user.totp_enabled:
                from apps.accounts.totp_views import PENDING_2FA_SESSION_KEY
                request.session[PENDING_2FA_SESSION_KEY] = user.pk
                request.session["kc_pending_2fa_next"] = "cms:dashboard"
                return redirect("administration:totp_verify")
            login(request, user)
            return redirect("cms:dashboard")
        messages.error(request, "Invalid credentials or insufficient permissions.")
    return render(request, "cms/login.html")


def cms_logout(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    logout(request)
    return redirect("cms:login")


def cms_dashboard(request):
    guard = _require_cms(request)
    if guard:
        return guard

    now = timezone.now()
    ctx = {
        "published_pages": Page.objects.filter(status=Page.Status.PUBLISHED).count(),
        "draft_pages": Page.objects.filter(status=Page.Status.DRAFT).count(),
        "published_articles": Article.objects.filter(status=Article.Status.PUBLISHED).count(),
        "draft_articles": Article.objects.filter(status=Article.Status.DRAFT).count(),
        "pending_articles": Article.objects.filter(status=Article.Status.PENDING_REVIEW).count(),
        "active_banners": Banner.objects.filter(is_active=True).filter(
            Q(start_date__isnull=True) | Q(start_date__lte=now),
            Q(end_date__isnull=True) | Q(end_date__gt=now),
        ).count(),
        "active_testimonials": Testimonial.objects.filter(
            is_active=True,
            is_featured=True,
            consent_confirmed=True,
        ).count(),
        "recent_pages": Page.objects.order_by("-updated_at")[:5],
        "recent_articles": Article.objects.order_by("-updated_at")[:5],
    }
    return render(request, "cms/dashboard/index.html", ctx)


# ══════════════════════════════════════════════════════════════════════════════
# PAGES
# ══════════════════════════════════════════════════════════════════════════════

def cms_pages(request):
    guard = _require_cms(request)
    if guard:
        return guard

    qs = Page.objects.order_by("title")
    status = request.GET.get("status", "")
    q = request.GET.get("q", "")
    if status:
        qs = qs.filter(status=status)
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(slug__icontains=q))

    paginator = Paginator(qs, 20)
    page = paginator.get_page(request.GET.get("page", 1))

    return render(request, "cms/pages/list.html", {
        "page_obj": page,
        "pages": page.object_list,
        "status_choices": Page.Status.choices,
        "status_filter": status,
        "query": q,
        "total": paginator.count,
        "can_create": _can_edit_pages(request.user),
    })


def cms_page_create(request):
    guard = _require_cms(request)
    if guard:
        return guard
    if not _can_edit_pages(request.user):
        messages.error(request, "You may not create website pages.")
        return redirect("cms:pages")

    if request.method == "POST":
        form = PageForm(request.POST, request.FILES)
        if form.is_valid():
            page = form.save(commit=False)
            page.status = (
                Page.Status.PENDING_REVIEW
                if request.POST.get("action") == "submit_for_review"
                else Page.Status.DRAFT
            )
            page.save()
            log_action(
                user=request.user,
                action=AuditLog.Action.CREATE,
                description=f"CMS: Page created: {page.title}",
                obj=page,
                request=request,
            )
            messages.success(request, f"'{page.title}' saved.")
            return redirect("cms:page_edit", pk=page.pk)
    else:
        form = PageForm()

    return render(request, "cms/pages/edit.html", {
        "form": form,
        "page_obj": Page(),
        "is_create": True,
        "can_edit_pages": True,
        "can_publish_pages": _can_publish_pages(request.user),
        "can_review_pages": _can_review_content(request.user),
    })


def cms_page_edit(request, pk):
    guard = _require_cms(request)
    if guard:
        return guard

    page_obj = get_object_or_404(Page, pk=pk)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "publish":
            if not _can_publish_pages(request.user):
                messages.error(request, "Only an authorised publisher may publish website pages.")
                return redirect("cms:page_edit", pk=pk)
            if page_obj.status != Page.Status.PENDING_REVIEW:
                messages.error(request, "Only pages submitted for review can be published.")
                return redirect("cms:page_edit", pk=pk)
            page_obj.status = Page.Status.PUBLISHED
            page_obj.published_at = timezone.now()
            page_obj.save(update_fields=["status", "published_at", "updated_at"])
            log_action(user=request.user, action=AuditLog.Action.UPDATE,
                       description=f"CMS: Page published: {page_obj.title}", obj=page_obj, request=request)
            messages.success(request, f"'{page_obj.title}' published.")
        elif action == "unpublish":
            if not _can_publish_pages(request.user):
                messages.error(request, "Only an authorised publisher may unpublish website pages.")
                return redirect("cms:page_edit", pk=pk)
            if page_obj.status != Page.Status.PUBLISHED:
                messages.error(request, "Only published pages can be unpublished.")
                return redirect("cms:page_edit", pk=pk)
            page_obj.status = Page.Status.DRAFT
            page_obj.save(update_fields=["status", "updated_at"])
            log_action(user=request.user, action=AuditLog.Action.UPDATE,
                       description=f"CMS: Page unpublished: {page_obj.title}", obj=page_obj, request=request)
            messages.success(request, f"'{page_obj.title}' reverted to draft.")
        elif action == "return_for_revision":
            if not _can_review_content(request.user):
                return HttpResponseForbidden("You may not review website pages.")
            if page_obj.status != Page.Status.PENDING_REVIEW:
                messages.error(request, "Only pages pending review can be returned.")
                return redirect("cms:page_edit", pk=pk)
            page_obj.status = Page.Status.DRAFT
            page_obj.save(update_fields=["status", "updated_at"])
            log_action(user=request.user, action=AuditLog.Action.UPDATE,
                       description=f"CMS: Page returned for revision: {page_obj.title}", obj=page_obj, request=request)
            messages.success(request, f"'{page_obj.title}' returned to draft.")
        elif action in {"save", "submit_for_review"}:
            if not _can_edit_pages(request.user):
                messages.error(request, "You may not edit website pages.")
                return redirect("cms:page_edit", pk=pk)
            if page_obj.status == Page.Status.PUBLISHED:
                messages.error(request, "Unpublish this page before editing it. The live page was not changed.")
                return redirect("cms:page_edit", pk=pk)
            form = PageForm(request.POST, request.FILES, instance=page_obj)
            if form.is_valid():
                page_obj = form.save(commit=False)
                page_obj.status = (
                    Page.Status.PENDING_REVIEW
                    if action == "submit_for_review"
                    else Page.Status.DRAFT
                )
                page_obj.save()
                log_action(user=request.user, action=AuditLog.Action.UPDATE,
                           description=f"CMS: Page saved: {page_obj.title}", obj=page_obj, request=request)
                messages.success(
                    request,
                    "Page submitted for review." if action == "submit_for_review" else "Page content saved.",
                )
                return redirect("cms:page_edit", pk=pk)
            return render(request, "cms/pages/edit.html", {
                "form": form,
                "page_obj": page_obj,
                "is_create": False,
                "can_edit_pages": _can_edit_pages(request.user),
                "can_publish_pages": _can_publish_pages(request.user),
                "can_review_pages": _can_review_content(request.user),
            })
        return redirect("cms:page_edit", pk=pk)

    return render(request, "cms/pages/edit.html", {
        "form": PageForm(instance=page_obj),
        "page_obj": page_obj,
        "is_create": False,
        "can_edit_pages": _can_edit_pages(request.user),
        "can_publish_pages": _can_publish_pages(request.user),
        "can_review_pages": _can_review_content(request.user),
    })


# ══════════════════════════════════════════════════════════════════════════════
# ARTICLES
# ══════════════════════════════════════════════════════════════════════════════

def cms_articles(request):
    guard = _require_cms(request)
    if guard:
        return guard

    qs = Article.objects.select_related("category").order_by("-updated_at")
    status = request.GET.get("status", "")
    if status in dict(Article.Status.choices):
        qs = qs.filter(status=status)
    paginator = Paginator(qs, 20)
    page = paginator.get_page(request.GET.get("page", 1))

    return render(request, "cms/articles/list.html", {
        "page_obj": page,
        "articles": page.object_list,
        "status_choices": Article.Status.choices,
        "status_filter": status,
        "categories": ArticleCategory.objects.filter(is_active=True),
        "can_edit_articles": _can_edit_pages(request.user),
        "can_publish_articles": _can_publish_pages(request.user),
        "can_review_articles": _can_review_content(request.user),
    })


def cms_article_publish(request, pk):
    guard = _require_cms(request)
    if guard:
        return guard

    article = get_object_or_404(Article, pk=pk)
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    new_status = request.POST.get("status")
    permitted = False
    if new_status == Article.Status.PUBLISHED:
        permitted = _can_publish_pages(request.user) and article.status == Article.Status.PENDING_REVIEW
        if permitted:
            article.published_at = timezone.now()
    elif new_status == Article.Status.DRAFT:
        permitted = (
            article.status == Article.Status.PENDING_REVIEW and _can_review_content(request.user)
        ) or (
            article.status == Article.Status.PUBLISHED and _can_publish_pages(request.user)
        )
    elif new_status == Article.Status.ARCHIVED:
        permitted = _can_publish_pages(request.user) and article.status != Article.Status.PENDING_REVIEW

    if not permitted:
        return HttpResponseForbidden("This article status transition is not permitted.")

    article.status = new_status
    article.save(update_fields=["status", "published_at", "updated_at"])
    log_action(user=request.user, action=AuditLog.Action.UPDATE,
               description=f"Article status set to {new_status}: {article.title}", obj=article, request=request)
    messages.success(request, f"Article status set to {article.get_status_display()}.")
    return redirect("cms:articles")


def cms_article_edit(request, pk):
    guard = _require_cms(request)
    if guard:
        return guard

    article = get_object_or_404(Article, pk=pk)

    if request.method == "POST":
        action = request.POST.get("action", "save")
        if action == "publish":
            request.POST = request.POST.copy()
            request.POST["status"] = Article.Status.PUBLISHED
            return cms_article_publish(request, pk)
        if not _can_edit_pages(request.user):
            return HttpResponseForbidden("You may not edit articles.")
        if article.status == Article.Status.PUBLISHED:
            messages.error(request, "Unpublish this article before editing it. The live article was not changed.")
            return redirect("cms:article_edit", pk=pk)
        if action not in {"save", "submit_for_review"}:
            return HttpResponseForbidden("This article action is not permitted.")

        form = ArticleForm(request.POST, request.FILES, instance=article)
        if form.is_valid():
            article = form.save(commit=False)
            article.status = (
                Article.Status.PENDING_REVIEW
                if action == "submit_for_review"
                else Article.Status.DRAFT
            )
            article.author = article.author or request.user
            article.save()
            log_action(user=request.user, action=AuditLog.Action.UPDATE,
                       description=f"CMS: Article saved: {article.title}", obj=article, request=request)
            messages.success(
                request,
                "Article submitted for review." if action == "submit_for_review" else "Article saved as draft.",
            )
            return redirect("cms:article_edit", pk=pk)
    else:
        form = ArticleForm(instance=article)

    return render(request, "cms/articles/edit.html", {
        "article": article,
        "form": form,
        "categories": ArticleCategory.objects.filter(is_active=True),
        "status_choices": Article.Status.choices,
        "can_edit_articles": _can_edit_pages(request.user),
        "can_publish_articles": _can_publish_pages(request.user),
        "can_review_articles": _can_review_content(request.user),
    })


def cms_article_create(request):
    guard = _require_cms(request)
    if guard:
        return guard

    if not _can_edit_pages(request.user):
        return HttpResponseForbidden("You may not create articles.")

    if request.method == "POST":
        action = request.POST.get("action", "save")
        if action not in {"save", "submit_for_review", "publish"}:
            return HttpResponseForbidden("This article action is not permitted.")
        form = ArticleForm(request.POST, request.FILES)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.status = (
                Article.Status.PENDING_REVIEW
                if action in {"submit_for_review", "publish"}
                else Article.Status.DRAFT
            )
            article.save()
            log_action(user=request.user, action=AuditLog.Action.CREATE,
                       description=f"CMS: Article created: {article.title}", obj=article, request=request)
            messages.success(request, f"Article '{article.title}' saved for review.")
            return redirect("cms:article_edit", pk=article.pk)
    else:
        form = ArticleForm()

    return render(request, "cms/articles/edit.html", {
        "article": None,
        "form": form,
        "categories": ArticleCategory.objects.filter(is_active=True),
        "status_choices": Article.Status.choices,
        "can_edit_articles": True,
        "can_publish_articles": _can_publish_pages(request.user),
        "can_review_articles": _can_review_content(request.user),
    })


# ══════════════════════════════════════════════════════════════════════════════
# HOMEPAGE SECTIONS
# ══════════════════════════════════════════════════════════════════════════════

def cms_homepage(request):
    guard = _require_cms(request)
    if guard:
        return guard
    denied = _require_roles(request, SITE_CONFIGURATION_ROLES)
    if denied:
        return denied

    from apps.core.models import HomepageSection
    sections = HomepageSection.objects.order_by("display_order")

    if request.method == "POST":
        section_key = request.POST.get("section_key")
        section = HomepageSection.objects.filter(key=section_key).first()
        if not section:
            messages.error(request, "Section not found.")
            return redirect("cms:homepage")

        action = request.POST.get("action")
        if action == "toggle":
            section.is_enabled = not section.is_enabled
            section.save(update_fields=["is_enabled", "updated_at"])
            state = "enabled" if section.is_enabled else "disabled"
            messages.success(request, f"'{section}' {state}.")
        elif action == "save":
            cta_url = request.POST.get("cta_url", "").strip()
            if not _is_safe_site_link(cta_url):
                messages.error(request, "CTA URL must be a site path or an http(s) URL.")
                return redirect("cms:homepage")
            section.heading = request.POST.get("heading", "").strip()
            section.subheading = request.POST.get("subheading", "").strip()
            section.body = request.POST.get("body", "").strip()
            section.cta_label = request.POST.get("cta_label", "").strip()
            section.cta_url = cta_url
            section.save()
            messages.success(request, f"'{section}' saved.")
        return redirect("cms:homepage")

    return render(request, "cms/homepage.html", {"sections": sections})


# ══════════════════════════════════════════════════════════════════════════════
# NAVIGATION MENU EDITOR
# ══════════════════════════════════════════════════════════════════════════════

def cms_navigation(request):
    guard = _require_cms(request)
    if guard:
        return guard
    denied = _require_roles(request, SITE_CONFIGURATION_ROLES)
    if denied:
        return denied

    from apps.core.models import NavigationMenu
    menus = NavigationMenu.objects.prefetch_related(
        "items__children"
    ).order_by("location")

    if request.method == "POST":
        action = request.POST.get("action")
        menu_id = request.POST.get("menu_id")

        if action == "create_menu":
            location = request.POST.get("location")
            name = request.POST.get("name", "").strip()
            if location and name:
                NavigationMenu.objects.get_or_create(location=location, defaults={"name": name, "is_active": True})
                messages.success(request, f"Menu '{name}' created.")
            else:
                messages.error(request, "Name and location are required.")

        elif action == "toggle_menu" and menu_id:
            menu = NavigationMenu.objects.filter(pk=menu_id).first()
            if menu:
                menu.is_active = not menu.is_active
                menu.save(update_fields=["is_active"])
                messages.success(request, f"Menu '{menu.name}' {'enabled' if menu.is_active else 'disabled'}.")

        return redirect("cms:navigation")

    return render(request, "cms/navigation.html", {
        "menus": menus,
        "location_choices": NavigationMenu.Location.choices,
    })


def cms_navigation_items(request, pk):
    """Manage the items within a single navigation menu."""
    guard = _require_cms(request)
    if guard:
        return guard
    denied = _require_roles(request, SITE_CONFIGURATION_ROLES)
    if denied:
        return denied

    from apps.core.models import NavigationMenu, NavigationItem
    menu = get_object_or_404(NavigationMenu, pk=pk)
    top_items = NavigationItem.objects.filter(
        menu=menu, parent__isnull=True
    ).prefetch_related("children").order_by("display_order")

    if request.method == "POST":
        action = request.POST.get("action")
        item_id = request.POST.get("item_id")

        if action == "add_item":
            label = request.POST.get("label", "").strip()
            url = request.POST.get("url", "").strip()
            parent_id = request.POST.get("parent_id") or None
            try:
                order = int(request.POST.get("display_order", "0") or "0")
            except ValueError:
                order = None
            if label:
                if order is None or order < 0:
                    messages.error(request, "Display order must be a non-negative number.")
                    return redirect("cms:navigation_items", pk=pk)
                if not _is_safe_site_link(url):
                    messages.error(request, "Menu URL must be a site path or an http(s) URL.")
                    return redirect("cms:navigation_items", pk=pk)
                try:
                    parent_id = int(parent_id) if parent_id else None
                except ValueError:
                    messages.error(request, "Choose a valid parent menu item.")
                    return redirect("cms:navigation_items", pk=pk)
                parent = NavigationItem.objects.filter(pk=parent_id, menu=menu).first() if parent_id else None
                if parent and parent.parent_id:
                    messages.error(request, "Navigation menus support one level of nesting.")
                    return redirect("cms:navigation_items", pk=pk)
                NavigationItem.objects.create(
                    menu=menu, parent=parent,
                    label=label, url=url,
                    display_order=order,
                    is_active=True,
                    desktop_visible=request.POST.get("desktop_visible") == "on",
                    mobile_visible=request.POST.get("mobile_visible") == "on",
                    open_in_new_tab=request.POST.get("open_in_new_tab") == "on",
                )
                messages.success(request, f"Item '{label}' added.")
            else:
                messages.error(request, "Label is required.")

        elif action == "move_item" and item_id:
            item = NavigationItem.objects.filter(pk=item_id, menu=menu).first()
            direction = request.POST.get("direction")
            if item and direction in {"up", "down"}:
                siblings = list(
                    NavigationItem.objects.filter(
                        menu=menu,
                        parent_id=item.parent_id,
                    ).order_by("display_order", "pk")
                )
                current_index = next(
                    index for index, sibling in enumerate(siblings)
                    if sibling.pk == item.pk
                )
                neighbor_index = current_index + (-1 if direction == "up" else 1)
                if 0 <= neighbor_index < len(siblings):
                    siblings[current_index], siblings[neighbor_index] = (
                        siblings[neighbor_index],
                        siblings[current_index],
                    )
                    for order, sibling in enumerate(siblings):
                        sibling.display_order = order
                    NavigationItem.objects.bulk_update(siblings, ["display_order"])
                    messages.success(request, "Menu item order updated.")

        elif action == "toggle_item" and item_id:
            item = NavigationItem.objects.filter(pk=item_id, menu=menu).first()
            if item:
                item.is_active = not item.is_active
                item.save(update_fields=["is_active"])
                messages.success(request, f"Item '{item.label}' {'enabled' if item.is_active else 'disabled'}.")

        elif action == "delete_item" and item_id:
            NavigationItem.objects.filter(pk=item_id, menu=menu).delete()
            messages.success(request, "Item removed.")

        elif action == "reorder":
            # Accept a comma-separated list of item PKs in new order
            order_str = request.POST.get("order", "")
            pks = [p for p in order_str.split(",") if p.strip().isdigit()]
            for idx, pk_str in enumerate(pks):
                NavigationItem.objects.filter(pk=int(pk_str), menu=menu).update(display_order=idx)
            messages.success(request, "Order saved.")

        return redirect("cms:navigation_items", pk=pk)

    return render(request, "cms/navigation_items.html", {
        "menu": menu,
        "top_items": top_items,
    })


def cms_navigation_item_edit(request, pk, item_pk):
    guard = _require_cms(request)
    if guard:
        return guard
    denied = _require_roles(request, SITE_CONFIGURATION_ROLES)
    if denied:
        return denied

    from apps.core.models import NavigationItem, NavigationMenu
    menu = get_object_or_404(NavigationMenu, pk=pk)
    item = get_object_or_404(NavigationItem, pk=item_pk, menu=menu)

    if request.method == "POST":
        form = NavigationItemForm(request.POST, instance=item, menu=menu)
        if form.is_valid():
            saved_item = form.save()
            log_action(
                user=request.user,
                action=AuditLog.Action.UPDATE,
                description=f"Navigation item updated: {saved_item.label}",
                obj=saved_item,
                request=request,
            )
            messages.success(request, f"Item '{saved_item.label}' updated.")
            return redirect("cms:navigation_items", pk=menu.pk)
    else:
        form = NavigationItemForm(instance=item, menu=menu)

    return render(request, "cms/content_form.html", {
        "page_title": f"Edit navigation item: {item.label}",
        "page_description": f"Update the link and visibility settings for {menu.name}.",
        "form": form,
        "cancel_url": reverse("cms:navigation_items", kwargs={"pk": menu.pk}),
        "submit_label": "Save navigation item",
    })


# ══════════════════════════════════════════════════════════════════════════════
# SEO REDIRECT MANAGER
# ══════════════════════════════════════════════════════════════════════════════

def cms_redirects(request):
    guard = _require_cms(request)
    if guard:
        return guard
    denied = _require_roles(request, SEO_MANAGER_ROLES)
    if denied:
        return denied

    from apps.seo.models import Redirect
    redirects = Redirect.objects.order_by("from_path")

    if request.method == "POST":
        action = request.POST.get("action")
        pk = request.POST.get("pk")

        if action == "create":
            from_path = request.POST.get("from_path", "").strip()
            to_path = request.POST.get("to_path", "").strip()
            redirect_type = request.POST.get("redirect_type", "301")
            note = request.POST.get("note", "").strip()

            if not from_path or not to_path:
                messages.error(request, "Both source and destination paths are required.")
            elif not from_path.startswith("/") or from_path.startswith("//") or "\\" in from_path:
                messages.error(request, "Source path must start with /")
            elif from_path == to_path:
                messages.error(request, "Source and destination must differ.")
            elif redirect_type not in dict(Redirect.RedirectType.choices):
                messages.error(request, "Choose a valid redirect type.")
            elif not (
                to_path.startswith("/") and not to_path.startswith("//") and "\\" not in to_path
            ) and not _is_safe_http_url(to_path):
                messages.error(request, "Destination must be a site path or an http(s) URL.")
            elif Redirect.objects.filter(from_path=from_path).exists():
                messages.error(request, f"A redirect from '{from_path}' already exists.")
            else:
                r = Redirect.objects.create(
                    from_path=from_path,
                    to_path=to_path,
                    redirect_type=redirect_type,
                    note=note,
                )
                log_action(user=request.user, action=AuditLog.Action.CREATE,
                           description=f"Redirect created: {r.from_path} → {r.to_path}", request=request)
                messages.success(request, f"Redirect created: {from_path} → {to_path}")

        elif action == "toggle" and pk:
            r = Redirect.objects.filter(pk=pk).first()
            if r:
                r.is_active = not r.is_active
                r.save(update_fields=["is_active", "updated_at"])
                messages.success(request, f"Redirect {'enabled' if r.is_active else 'disabled'}.")

        elif action == "delete" and pk:
            r = Redirect.objects.filter(pk=pk).first()
            if r:
                label = f"{r.from_path} → {r.to_path}"
                log_action(user=request.user, action=AuditLog.Action.DELETE,
                           description=f"Redirect deleted: {label}", request=request)
                r.delete()
                messages.success(request, f"Redirect deleted.")

        return redirect("cms:redirects")

    return render(request, "cms/redirects.html", {
        "redirects": redirects,
        "redirect_type_choices": Redirect.RedirectType.choices,
    })


# ══════════════════════════════════════════════════════════════════════════════
# BANNERS
# ══════════════════════════════════════════════════════════════════════════════

def cms_banners(request):
    guard = _require_cms(request)
    if guard:
        return guard
    denied = _require_roles(request, MEDIA_MANAGER_ROLES)
    if denied:
        return denied

    from apps.marketing.models import Banner
    banners = Banner.objects.order_by("display_order")

    if request.method == "POST":
        action = request.POST.get("action")
        pk = request.POST.get("pk")

        if action == "toggle" and pk:
            banner = Banner.objects.filter(pk=pk).first()
            if banner:
                banner.is_active = not banner.is_active
                banner.save(update_fields=["is_active"])
                messages.success(request, f"Banner '{banner.name}' {'enabled' if banner.is_active else 'disabled'}.")

        elif action == "delete" and pk:
            Banner.objects.filter(pk=pk).delete()
            messages.success(request, "Banner deleted.")

        elif action == "create":
            from apps.marketing.models import Banner as _B
            name = request.POST.get("name", "").strip()
            heading = request.POST.get("heading", "")
            subheading = request.POST.get("subheading", "")
            cta_label = request.POST.get("cta_label", "")
            cta_url = request.POST.get("cta_url", "").strip()
            if name:
                if not _is_safe_site_link(cta_url):
                    messages.error(request, "CTA URL must be a site path or an http(s) URL.")
                    return redirect("cms:banners")
                b = _B.objects.create(
                    name=name, heading=heading, subheading=subheading,
                    cta_label=cta_label, cta_url=cta_url,
                    is_active=True,
                )
                if request.FILES.get("desktop_image"):
                    b.desktop_image = request.FILES["desktop_image"]
                if request.FILES.get("mobile_image"):
                    b.mobile_image = request.FILES["mobile_image"]
                b.save()
                messages.success(request, f"Banner '{b.name}' created.")

        return redirect("cms:banners")

    return render(request, "cms/banners.html", {"banners": banners})


def cms_banner_edit(request, pk):
    guard = _require_cms(request)
    if guard:
        return guard
    denied = _require_roles(request, MEDIA_MANAGER_ROLES)
    if denied:
        return denied

    from apps.marketing.models import Banner
    banner = get_object_or_404(Banner, pk=pk)

    if request.method == "POST":
        form = BannerForm(request.POST, request.FILES, instance=banner)
        if form.is_valid():
            banner = form.save()
            log_action(
                user=request.user,
                action=AuditLog.Action.UPDATE,
                description=f"Banner updated: {banner.name}",
                obj=banner,
                request=request,
            )
            messages.success(request, f"Banner '{banner.name}' updated.")
            return redirect("cms:banners")
    else:
        form = BannerForm(instance=banner)

    return render(request, "cms/content_form.html", {
        "page_title": f"Edit banner: {banner.name}",
        "page_description": "Update the banner copy, imagery, link and display schedule.",
        "form": form,
        "cancel_url": reverse("cms:banners"),
        "submit_label": "Save banner",
        "multipart": True,
    })


# ══════════════════════════════════════════════════════════════════════════════
# FAQS
# ══════════════════════════════════════════════════════════════════════════════

def cms_faqs(request):
    guard = _require_cms(request)
    if guard:
        return guard
    denied = _require_roles(request, PAGE_EDITOR_ROLES | PAGE_PUBLISHER_ROLES)
    if denied:
        return denied

    from apps.faqs.models import FAQ, FAQCategory
    categories = FAQCategory.objects.prefetch_related("faqs").order_by("display_order")

    if request.method == "POST":
        action = request.POST.get("action")
        pk = request.POST.get("pk")

        if action == "toggle" and pk:
            faq = FAQ.objects.filter(pk=pk).first()
            if faq:
                faq.is_published = not faq.is_published
                faq.save(update_fields=["is_published"])
                messages.success(request, f"FAQ {'published' if faq.is_published else 'unpublished'}.")

        elif action == "feature" and pk:
            faq = FAQ.objects.filter(pk=pk).first()
            if faq:
                faq.is_featured = not faq.is_featured
                faq.save(update_fields=["is_featured"])
                messages.success(request, f"FAQ {'featured' if faq.is_featured else 'unfeatured'}.")

        elif action == "create":
            cat_id = request.POST.get("category")
            question = request.POST.get("question", "").strip()
            answer = request.POST.get("answer", "").strip()
            cat = FAQCategory.objects.filter(pk=cat_id).first() if cat_id else None
            if question and answer and cat:
                FAQ.objects.create(
                    question=question, answer=answer, category=cat,
                    is_published=True, is_featured=False,
                )
                messages.success(request, "FAQ added.")
            else:
                messages.error(request, "Question, answer, and category are required.")

        elif action == "delete" and pk:
            FAQ.objects.filter(pk=pk).delete()
            messages.success(request, "FAQ deleted.")

        return redirect("cms:faqs")

    return render(request, "cms/faqs.html", {"categories": categories})


def cms_faq_edit(request, pk):
    guard = _require_cms(request)
    if guard:
        return guard
    denied = _require_roles(request, PAGE_EDITOR_ROLES | PAGE_PUBLISHER_ROLES)
    if denied:
        return denied

    from apps.faqs.models import FAQ
    faq = get_object_or_404(FAQ, pk=pk)

    if request.method == "POST":
        form = FAQForm(request.POST, instance=faq)
        if form.is_valid():
            faq = form.save()
            log_action(
                user=request.user,
                action=AuditLog.Action.UPDATE,
                description=f"FAQ updated: {faq.question}",
                obj=faq,
                request=request,
            )
            messages.success(request, "FAQ updated.")
            return redirect("cms:faqs")
    else:
        form = FAQForm(instance=faq)

    return render(request, "cms/content_form.html", {
        "page_title": "Edit FAQ",
        "page_description": "Update the answer and its product/category placement.",
        "form": form,
        "cancel_url": reverse("cms:faqs"),
        "submit_label": "Save FAQ",
    })


# ══════════════════════════════════════════════════════════════════════════════
# TESTIMONIALS
# ══════════════════════════════════════════════════════════════════════════════

def cms_testimonials(request):
    guard = _require_cms(request)
    if guard:
        return guard
    denied = _require_roles(request, MEDIA_MANAGER_ROLES)
    if denied:
        return denied

    from apps.marketing.models import Testimonial
    testimonials = Testimonial.objects.order_by("display_order")

    if request.method == "POST":
        action = request.POST.get("action")
        pk = request.POST.get("pk")

        if action == "toggle" and pk:
            t = Testimonial.objects.filter(pk=pk).first()
            if t:
                if not t.is_active and not t.consent_confirmed:
                    messages.error(request, "Record written consent before publishing this testimonial.")
                else:
                    t.is_active = not t.is_active
                    t.is_featured = t.is_active
                    t.save(update_fields=["is_active", "is_featured"])
                    messages.success(request, f"Testimonial {'enabled' if t.is_active else 'disabled'}.")

        elif action == "consent" and pk:
            t = Testimonial.objects.filter(pk=pk).first()
            if t:
                t.consent_confirmed = request.POST.get("confirmed") == "yes"
                t.consent_confirmed_at = timezone.now() if t.consent_confirmed else None
                if not t.consent_confirmed:
                    t.is_active = False
                    t.is_featured = False
                    t.save(update_fields=[
                        "consent_confirmed",
                        "consent_confirmed_at",
                        "is_active",
                        "is_featured",
                    ])
                    messages.success(request, "Consent was revoked and the testimonial unpublished.")
                else:
                    t.save(update_fields=["consent_confirmed", "consent_confirmed_at"])
                    messages.success(request, "Written consent was recorded.")

        elif action == "create":
            from apps.marketing.models import Testimonial as _T
            name = request.POST.get("name", "").strip()
            title = request.POST.get("title", "").strip()
            content = request.POST.get("content", "").strip()
            if name and content:
                consent_confirmed = request.POST.get("consent_confirmed") == "yes"
                t = _T(
                    name=name,
                    title=title,
                    content=content,
                    is_active=False,
                    is_featured=False,
                    consent_confirmed=consent_confirmed,
                    consent_confirmed_at=timezone.now() if consent_confirmed else None,
                )
                if request.FILES.get("photo"):
                    t.photo = request.FILES["photo"]
                t.save()
                messages.success(request, f"Testimonial added for {name}. Enable it when authorisation is confirmed.")
            else:
                messages.error(request, "Name and content are required.")

        elif action == "delete" and pk:
            Testimonial.objects.filter(pk=pk).delete()
            messages.success(request, "Testimonial deleted.")

        return redirect("cms:testimonials")

    return render(request, "cms/testimonials.html", {"testimonials": testimonials})


def cms_testimonial_edit(request, pk):
    guard = _require_cms(request)
    if guard:
        return guard
    denied = _require_roles(request, MEDIA_MANAGER_ROLES)
    if denied:
        return denied

    from apps.marketing.models import Testimonial
    testimonial = get_object_or_404(Testimonial, pk=pk)

    if request.method == "POST":
        form = TestimonialForm(
            request.POST,
            request.FILES,
            instance=testimonial,
        )
        if form.is_valid():
            consent_must_be_reconfirmed = testimonial.consent_confirmed and any(
                field in form.changed_data
                for field in ("name", "title", "content", "photo", "product")
            )
            testimonial = form.save(commit=False)
            if consent_must_be_reconfirmed:
                testimonial.consent_confirmed = False
                testimonial.consent_confirmed_at = None
                testimonial.is_active = False
                testimonial.is_featured = False
            testimonial.save()
            log_action(
                user=request.user,
                action=AuditLog.Action.UPDATE,
                description=f"Testimonial updated: {testimonial.name}",
                obj=testimonial,
                request=request,
            )
            if consent_must_be_reconfirmed:
                messages.warning(
                    request,
                    "Testimonial content changed. It was unpublished and requires renewed written consent.",
                )
            else:
                messages.success(request, "Testimonial updated.")
            return redirect("cms:testimonials")
    else:
        form = TestimonialForm(instance=testimonial)

    return render(request, "cms/content_form.html", {
        "page_title": f"Edit testimonial: {testimonial.name}",
        "page_description": "Update the testimonial. Changes to the customer's identity, quote or photo require renewed consent.",
        "form": form,
        "cancel_url": reverse("cms:testimonials"),
        "submit_label": "Save testimonial",
        "multipart": True,
    })


# ══════════════════════════════════════════════════════════════════════════════
# NEWSLETTER SUBSCRIBERS
# ══════════════════════════════════════════════════════════════════════════════

def cms_newsletter(request):
    guard = _require_cms(request)
    if guard:
        return guard
    denied = _require_roles(request, MARKETING_MANAGER_ROLES)
    if denied:
        return denied

    from apps.marketing.models import NewsletterSubscriber
    from django.core.paginator import Paginator
    import csv
    from django.http import HttpResponse as _HR

    q = request.GET.get("q", "")
    qs = NewsletterSubscriber.objects.order_by("-subscribed_at")
    if q:
        from django.db.models import Q
        qs = qs.filter(Q(email__icontains=q) | Q(name__icontains=q))

    if "export" in request.GET:
        response = _HR(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="newsletter_subscribers.csv"'
        writer = csv.writer(response)
        writer.writerow(["Email", "Name", "Active", "Subscribed"])
        for sub in qs:
            writer.writerow([
                _csv_safe(sub.email),
                _csv_safe(sub.name),
                sub.is_active,
                sub.subscribed_at.strftime("%Y-%m-%d"),
            ])
        return response

    if request.method == "POST":
        action = request.POST.get("action")
        pk = request.POST.get("pk")
        if action == "unsubscribe" and pk:
            subscriber = NewsletterSubscriber.objects.filter(pk=pk, is_active=True).first()
            if subscriber:
                subscriber.is_active = False
                subscriber.unsubscribed_at = timezone.now()
                subscriber.save(update_fields=["is_active", "unsubscribed_at"])
                messages.success(request, "Subscriber suppressed from future marketing emails.")
        return redirect("cms:newsletter")

    paginator = Paginator(qs, 50)
    page = paginator.get_page(request.GET.get("page", 1))
    return render(request, "cms/newsletter.html", {
        "page_obj": page,
        "subscribers": page.object_list,
        "total": paginator.count,
        "active": NewsletterSubscriber.objects.filter(is_active=True).count(),
        "query": q,
    })


# ══════════════════════════════════════════════════════════════════════════════
# NEWSLETTER BROADCAST
# ══════════════════════════════════════════════════════════════════════════════

def cms_newsletter_send(request):
    guard = _require_cms(request)
    if guard:
        return guard
    denied = _require_roles(request, MARKETING_MANAGER_ROLES)
    if denied:
        return denied

    total_active = NewsletterSubscriber.objects.filter(is_active=True).count()

    if request.method == "POST":
        subject = request.POST.get("subject", "").strip()
        body = request.POST.get("body", "").strip()

        if request.POST.get("step") == "preview" and (not subject or not body):
            messages.error(request, "Subject and body are required.")
            return render(request, "cms/newsletter_send.html", {
                "total_active": total_active, "subject": subject, "body": body,
            })

        if request.POST.get("step") == "preview":
            request.session["cms_newsletter_preview"] = {
                "subject": subject,
                "body": body,
                "created_at": timezone.now().timestamp(),
            }
            return render(request, "cms/newsletter_send.html", {
                "total_active": total_active,
                "subject": subject,
                "body": body,
                "preview": True,
            })

        if request.POST.get("step") == "send":
            preview = request.session.pop("cms_newsletter_preview", None)
            if not preview or timezone.now().timestamp() - preview.get("created_at", 0) > 300:
                messages.error(request, "The preview expired. Review the newsletter again before queuing it.")
                return redirect("cms:newsletter_send")

            subject = preview["subject"]
            body = preview["body"]
            subscribers = NewsletterSubscriber.objects.filter(is_active=True).order_by("pk")
            recipient_count = subscribers.count()
            with transaction.atomic():
                broadcast = NewsletterBroadcast.objects.create(
                    subject=subject,
                    body=body,
                    status=(
                        NewsletterBroadcast.Status.QUEUED
                        if recipient_count
                        else NewsletterBroadcast.Status.COMPLETED
                    ),
                    recipient_count=recipient_count,
                    created_by=request.user,
                    completed_at=timezone.now() if not recipient_count else None,
                )
                for offset in range(0, recipient_count, 500):
                    NewsletterBroadcastRecipient.objects.bulk_create([
                        NewsletterBroadcastRecipient(
                            broadcast=broadcast,
                            email=subscriber.email,
                            name=subscriber.name,
                            unsubscribe_token=subscriber.unsubscribe_token,
                        )
                        for subscriber in subscribers[offset:offset + 500]
                    ])

            log_action(
                user=request.user,
                action=AuditLog.Action.CREATE,
                description=f"Newsletter broadcast queued: '{subject}' ({recipient_count} recipients)",
                obj=broadcast,
                request=request,
            )
            messages.success(
                request,
                f"Newsletter queued as broadcast #{broadcast.pk} for {recipient_count} active subscribers.",
            )
            return redirect("cms:newsletter")

    return render(request, "cms/newsletter_send.html", {
        "total_active": total_active,
    })

"""
cms_app/views.py — CMS dashboard views.

CMS users manage website content only. They never see customer records,
loan applications, or internal CRM data.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q

from apps.pages.models import Page
from apps.blog.models import Article, ArticleCategory
from apps.marketing.models import Banner, Testimonial
from apps.audit.services import log_action
from apps.audit.models import AuditLog


def _require_cms(request):
    """Return None if the user may use the CMS, else a redirect response."""
    if not request.user.is_authenticated or not getattr(request.user, "is_cms_user", False):
        return redirect("cms:login")
    return None


def cms_login(request):
    if request.user.is_authenticated and getattr(request.user, "is_cms_user", False):
        return redirect("cms:dashboard")
    if request.method == "POST":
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
    logout(request)
    return redirect("cms:login")


def cms_dashboard(request):
    guard = _require_cms(request)
    if guard:
        return guard

    ctx = {
        "published_pages": Page.objects.filter(status=Page.Status.PUBLISHED).count(),
        "draft_pages": Page.objects.filter(status=Page.Status.DRAFT).count(),
        "published_articles": Article.objects.filter(status=Article.Status.PUBLISHED).count(),
        "draft_articles": Article.objects.filter(status=Article.Status.DRAFT).count(),
        "pending_articles": Article.objects.filter(status=Article.Status.PENDING_REVIEW).count(),
        "active_banners": Banner.objects.filter(is_active=True).count(),
        "active_testimonials": Testimonial.objects.filter(is_active=True).count(),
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
    })


def cms_page_edit(request, pk):
    guard = _require_cms(request)
    if guard:
        return guard

    page_obj = get_object_or_404(Page, pk=pk)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "publish":
            page_obj.status = Page.Status.PUBLISHED
            page_obj.save(update_fields=["status", "updated_at"])
            log_action(user=request.user, action=AuditLog.Action.UPDATE,
                       description=f"CMS: Page published: {page_obj.title}", obj=page_obj, request=request)
            messages.success(request, f"'{page_obj.title}' published.")
        elif action == "unpublish":
            page_obj.status = Page.Status.DRAFT
            page_obj.save(update_fields=["status", "updated_at"])
            log_action(user=request.user, action=AuditLog.Action.UPDATE,
                       description=f"CMS: Page unpublished: {page_obj.title}", obj=page_obj, request=request)
            messages.success(request, f"'{page_obj.title}' reverted to draft.")
        elif action == "save":
            page_obj.title = request.POST.get("title", page_obj.title)
            page_obj.introduction = request.POST.get("introduction", "")
            page_obj.content = request.POST.get("content", "")
            page_obj.meta_title = request.POST.get("meta_title", "")
            page_obj.meta_description = request.POST.get("meta_description", "")
            page_obj.save()
            log_action(user=request.user, action=AuditLog.Action.UPDATE,
                       description=f"CMS: Page saved: {page_obj.title}", obj=page_obj, request=request)
            messages.success(request, "Page content saved.")
        return redirect("cms:page_edit", pk=pk)

    return render(request, "cms/pages/edit.html", {"page_obj": page_obj})


# ══════════════════════════════════════════════════════════════════════════════
# ARTICLES
# ══════════════════════════════════════════════════════════════════════════════

def cms_articles(request):
    guard = _require_cms(request)
    if guard:
        return guard

    qs = Article.objects.select_related("category").order_by("-updated_at")
    status = request.GET.get("status", "")
    if status:
        qs = qs.filter(status=status)

    return render(request, "cms/articles/list.html", {
        "articles": qs,
        "status_choices": Article.Status.choices,
        "status_filter": status,
        "categories": ArticleCategory.objects.filter(is_active=True),
    })


def cms_article_publish(request, pk):
    guard = _require_cms(request)
    if guard:
        return guard

    article = get_object_or_404(Article, pk=pk)
    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status in dict(Article.Status.choices):
            article.status = new_status
            article.save(update_fields=["status", "updated_at"])
            log_action(user=request.user, action=AuditLog.Action.UPDATE,
                       description=f"Article status set to {new_status}: {article.title}", obj=article, request=request)
            messages.success(request, f"Article status set to {article.get_status_display()}.")
    return redirect("cms:articles")


def cms_article_edit(request, pk):
    guard = _require_cms(request)
    if guard:
        return guard

    from apps.blog.models import Article, ArticleCategory
    article = get_object_or_404(Article, pk=pk)

    if request.method == "POST":
        action = request.POST.get("action", "save")
        article.title = request.POST.get("title", article.title)
        article.summary = request.POST.get("summary", "")
        article.content = request.POST.get("content", "")
        article.meta_title = request.POST.get("meta_title", "")
        article.meta_description = request.POST.get("meta_description", "")

        cat_id = request.POST.get("category")
        if cat_id:
            cat = ArticleCategory.objects.filter(pk=cat_id).first()
            if cat:
                article.category = cat

        if request.FILES.get("featured_image"):
            article.featured_image = request.FILES["featured_image"]

        if action == "publish":
            from django.utils import timezone
            article.status = Article.Status.PUBLISHED
            if not article.published_at:
                article.published_at = timezone.now()

        article.save()
        messages.success(request, "Article saved." if action == "save" else "Article published.")
        return redirect("cms:article_edit", pk=pk)

    return render(request, "cms/articles/edit.html", {
        "article": article,
        "categories": Article.category.field.related_model.objects.filter(is_active=True),
        "status_choices": Article.Status.choices,
    })


def cms_article_create(request):
    guard = _require_cms(request)
    if guard:
        return guard

    from apps.blog.models import Article, ArticleCategory
    from django.utils import timezone

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        cat_id = request.POST.get("category")
        if not title:
            messages.error(request, "Title is required.")
            return render(request, "cms/articles/edit.html", {
                "article": None,
                "categories": ArticleCategory.objects.filter(is_active=True),
                "status_choices": Article.Status.choices,
            })

        cat = ArticleCategory.objects.filter(pk=cat_id).first() or ArticleCategory.objects.first()
        article = Article(
            title=title,
            category=cat,
            summary=request.POST.get("summary", ""),
            content=request.POST.get("content", ""),
            status=Article.Status.DRAFT,
        )
        if request.FILES.get("featured_image"):
            article.featured_image = request.FILES["featured_image"]
        article.save()
        messages.success(request, f"Article '{title}' created.")
        return redirect("cms:article_edit", pk=article.pk)

    from apps.blog.models import ArticleCategory
    return render(request, "cms/articles/edit.html", {
        "article": None,
        "categories": ArticleCategory.objects.filter(is_active=True),
        "status_choices": Article.Status.choices,
    })


# ══════════════════════════════════════════════════════════════════════════════
# HOMEPAGE SECTIONS
# ══════════════════════════════════════════════════════════════════════════════

def cms_homepage(request):
    guard = _require_cms(request)
    if guard:
        return guard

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
            section.heading = request.POST.get("heading", "")
            section.subheading = request.POST.get("subheading", "")
            section.body = request.POST.get("body", "")
            section.cta_label = request.POST.get("cta_label", "")
            section.cta_url = request.POST.get("cta_url", "")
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
            order = int(request.POST.get("display_order", "0") or "0")
            if label:
                parent = NavigationItem.objects.filter(pk=parent_id, menu=menu).first() if parent_id else None
                NavigationItem.objects.create(
                    menu=menu, parent=parent,
                    label=label, url=url,
                    display_order=order,
                    is_active=True,
                )
                messages.success(request, f"Item '{label}' added.")
            else:
                messages.error(request, "Label is required.")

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


# ══════════════════════════════════════════════════════════════════════════════
# SEO REDIRECT MANAGER
# ══════════════════════════════════════════════════════════════════════════════

def cms_redirects(request):
    guard = _require_cms(request)
    if guard:
        return guard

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
            elif not from_path.startswith("/"):
                messages.error(request, "Source path must start with /")
            elif from_path == to_path:
                messages.error(request, "Source and destination must differ.")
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
            cta_label = request.POST.get("cta_label", "")
            cta_url = request.POST.get("cta_url", "")
            if name:
                b = _B.objects.create(
                    name=name, heading=heading,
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


# ══════════════════════════════════════════════════════════════════════════════
# FAQS
# ══════════════════════════════════════════════════════════════════════════════

def cms_faqs(request):
    guard = _require_cms(request)
    if guard:
        return guard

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


# ══════════════════════════════════════════════════════════════════════════════
# TESTIMONIALS
# ══════════════════════════════════════════════════════════════════════════════

def cms_testimonials(request):
    guard = _require_cms(request)
    if guard:
        return guard

    from apps.marketing.models import Testimonial
    testimonials = Testimonial.objects.order_by("display_order")

    if request.method == "POST":
        action = request.POST.get("action")
        pk = request.POST.get("pk")

        if action == "toggle" and pk:
            t = Testimonial.objects.filter(pk=pk).first()
            if t:
                t.is_active = not t.is_active
                t.is_featured = t.is_active
                t.save(update_fields=["is_active", "is_featured"])
                messages.success(request, f"Testimonial {'enabled' if t.is_active else 'disabled'}.")

        elif action == "create":
            from apps.marketing.models import Testimonial as _T
            name = request.POST.get("name", "").strip()
            title = request.POST.get("title", "").strip()
            content = request.POST.get("content", "").strip()
            if name and content:
                t = _T(name=name, title=title, content=content, is_active=False, is_featured=False)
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


# ══════════════════════════════════════════════════════════════════════════════
# NEWSLETTER SUBSCRIBERS
# ══════════════════════════════════════════════════════════════════════════════

def cms_newsletter(request):
    guard = _require_cms(request)
    if guard:
        return guard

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
            writer.writerow([sub.email, sub.name, sub.is_active, sub.subscribed_at.strftime("%Y-%m-%d")])
        return response

    if request.method == "POST":
        action = request.POST.get("action")
        pk = request.POST.get("pk")
        if action == "unsubscribe" and pk:
            NewsletterSubscriber.objects.filter(pk=pk).update(is_active=False)
            messages.success(request, "Subscriber unsubscribed.")
        elif action == "resubscribe" and pk:
            NewsletterSubscriber.objects.filter(pk=pk).update(is_active=True)
            messages.success(request, "Subscriber reactivated.")
        elif action == "delete" and pk:
            NewsletterSubscriber.objects.filter(pk=pk).delete()
            messages.success(request, "Subscriber deleted.")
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

    from apps.marketing.models import NewsletterSubscriber
    from apps.notifications.services import send_email_notification

    total_active = NewsletterSubscriber.objects.filter(is_active=True).count()

    if request.method == "POST":
        subject = request.POST.get("subject", "").strip()
        body = request.POST.get("body", "").strip()

        if not subject or not body:
            messages.error(request, "Subject and body are required.")
            return render(request, "cms/newsletter_send.html", {
                "total_active": total_active, "subject": subject, "body": body,
            })

        # Confirm step — show preview first
        if request.POST.get("step") == "preview":
            return render(request, "cms/newsletter_send.html", {
                "total_active": total_active,
                "subject": subject,
                "body": body,
                "preview": True,
            })

        # Send step
        if request.POST.get("step") == "send":
            sent = 0
            failed = 0
            subscribers = NewsletterSubscriber.objects.filter(is_active=True)
            for sub in subscribers:
                log = send_email_notification(
                    "newsletter_broadcast",
                    sub.email,
                    {"name": sub.name or sub.email, "subject": subject, "body": body},
                )
                if log and log.status == "sent":
                    sent += 1
                else:
                    failed += 1

            log_action(
                user=request.user,
                action=AuditLog.Action.UPDATE,
                description=f"Newsletter sent: '{subject}' to {sent} subscribers ({failed} failed)",
                request=request,
            )
            messages.success(
                request,
                f"Newsletter dispatched — {sent} sent, {failed} failed.",
            )
            return redirect("cms:newsletter")

    return render(request, "cms/newsletter_send.html", {
        "total_active": total_active,
    })

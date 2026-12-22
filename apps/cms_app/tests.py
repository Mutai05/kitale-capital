from types import SimpleNamespace
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.blog.models import Article, ArticleCategory
from apps.marketing.models import (
    Banner,
    NewsletterBroadcast,
    NewsletterBroadcastRecipient,
    NewsletterSubscriber,
    Testimonial,
)
from apps.faqs.models import FAQ, FAQCategory
from apps.notifications.models import NotificationLog
from apps.pages.models import Page
from apps.core.models import NavigationItem, NavigationMenu


class CmsTwoFactorTests(TestCase):
    def test_cms_login_stages_totp_for_enabled_user(self):
        user = User.objects.create_user(
            email="cms@example.com",
            password="StrongPassword1!",
            first_name="CMS",
            last_name="Editor",
            role=User.Role.CMS_ADMIN,
            is_staff=True,
            totp_enabled=True,
            totp_secret="JBSWY3DPEHPK3PXP",
        )

        response = self.client.post(
            reverse("cms:login"),
            {"email": user.email, "password": "StrongPassword1!"},
        )

        self.assertRedirects(response, reverse("administration:totp_verify"), fetch_redirect_response=False)
        session = self.client.session
        self.assertEqual(session["kc_pending_2fa_user_pk"], user.pk)
        self.assertEqual(session["kc_pending_2fa_next"], "cms:dashboard")


class CmsPageWorkflowTests(TestCase):
    def setUp(self):
        self.editor = User.objects.create_user(
            email="editor@example.com",
            password="StrongPassword1!",
            first_name="Content",
            last_name="Editor",
            role=User.Role.CONTENT_EDITOR,
        )
        self.client.force_login(self.editor)

    def test_content_editor_can_create_a_draft_page(self):
        response = self.client.post(
            reverse("cms:page_create"),
            {
                "title": "Community Finance",
                "slug": "community-finance",
                "introduction": "Financial support for local communities.",
                "content": "Learn about our community products.",
                "meta_title": "Community Finance",
                "meta_description": "Information about community financing.",
            },
        )

        page = Page.objects.get(slug="community-finance")
        self.assertRedirects(
            response,
            reverse("cms:page_edit", kwargs={"pk": page.pk}),
        )
        self.assertEqual(page.status, Page.Status.DRAFT)

    def test_content_editor_cannot_publish_pages(self):
        page = Page.objects.create(
            title="Draft Page",
            slug="draft-page",
            status=Page.Status.DRAFT,
        )

        response = self.client.post(
            reverse("cms:page_edit", kwargs={"pk": page.pk}),
            {"action": "publish"},
        )

        self.assertRedirects(
            response,
            reverse("cms:page_edit", kwargs={"pk": page.pk}),
        )
        page.refresh_from_db()
        self.assertEqual(page.status, Page.Status.DRAFT)

    def test_published_page_cannot_be_edited_until_unpublished(self):
        page = Page.objects.create(
            title="Live Page",
            slug="live-page",
            content="Original content",
            status=Page.Status.PUBLISHED,
        )

        response = self.client.post(
            reverse("cms:page_edit", kwargs={"pk": page.pk}),
            {
                "action": "save",
                "title": page.title,
                "introduction": "",
                "content": "Changed content",
                "meta_title": "",
                "meta_description": "",
            },
        )

        self.assertRedirects(
            response,
            reverse("cms:page_edit", kwargs={"pk": page.pk}),
        )
        page.refresh_from_db()
        self.assertEqual(page.status, Page.Status.PUBLISHED)
        self.assertEqual(page.content, "Original content")


class CmsArticleWorkflowTests(TestCase):
    def setUp(self):
        self.editor = User.objects.create_user(
            email="article-editor@example.com",
            password="StrongPassword1!",
            first_name="Article",
            last_name="Editor",
            role=User.Role.CONTENT_EDITOR,
        )
        self.publisher = User.objects.create_user(
            email="publisher@example.com",
            password="StrongPassword1!",
            first_name="Article",
            last_name="Publisher",
            role=User.Role.PUBLISHER,
        )
        self.category = ArticleCategory.objects.create(
            name="Financial Education",
            slug="financial-education",
        )
        self.client.force_login(self.editor)

    def _article_payload(self, **overrides):
        return {
            "title": "Budgeting for a small business",
            "category": self.category.pk,
            "summary": "A practical guide to budgeting.",
            "content": "Separate household and business finances.",
            "meta_title": "",
            "meta_description": "",
            **overrides,
        }

    def test_create_publish_action_submits_for_review_not_live(self):
        response = self.client.post(
            reverse("cms:article_create"),
            {**self._article_payload(), "action": "publish"},
        )

        article = Article.objects.get(title="Budgeting for a small business")
        self.assertEqual(article.status, Article.Status.PENDING_REVIEW)
        self.assertRedirects(
            response,
            reverse("cms:article_edit", kwargs={"pk": article.pk}),
        )

    def test_editor_cannot_publish_article(self):
        article = Article.objects.create(
            title="Draft article",
            slug="draft-article",
            category=self.category,
            summary="Summary",
            content="Draft content",
            status=Article.Status.PENDING_REVIEW,
        )

        response = self.client.post(
            reverse("cms:article_publish", kwargs={"pk": article.pk}),
            {"status": Article.Status.PUBLISHED},
        )

        self.assertEqual(response.status_code, 403)
        article.refresh_from_db()
        self.assertEqual(article.status, Article.Status.PENDING_REVIEW)

    def test_publisher_can_publish_only_reviewed_article(self):
        article = Article.objects.create(
            title="Reviewed article",
            slug="reviewed-article",
            category=self.category,
            summary="Summary",
            content="Reviewed content",
            status=Article.Status.PENDING_REVIEW,
        )
        self.client.force_login(self.publisher)

        response = self.client.post(
            reverse("cms:article_publish", kwargs={"pk": article.pk}),
            {"status": Article.Status.PUBLISHED},
        )

        self.assertRedirects(response, reverse("cms:articles"))
        article.refresh_from_db()
        self.assertEqual(article.status, Article.Status.PUBLISHED)
        self.assertIsNotNone(article.published_at)


class CmsNewsletterWorkflowTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(
            email="marketing@example.com",
            password="StrongPassword1!",
            first_name="Marketing",
            last_name="Manager",
            role=User.Role.CMS_ADMIN,
        )
        self.client.force_login(user)
        self.subscriber = NewsletterSubscriber.objects.create(
            email="subscriber@example.com",
            name="Subscriber",
        )

    def test_preview_then_queue_uses_immutable_preview_and_batched_delivery(self):
        send_url = reverse("cms:newsletter_send")
        payload = {
            "subject": "Financial literacy",
            "body": "Read our new guide.",
        }
        preview = self.client.post(send_url, {**payload, "step": "preview"})
        self.assertEqual(preview.status_code, 200)

        response = self.client.post(
            send_url,
            {
                **payload,
                "subject": "Changed after preview",
                "body": "Changed body",
                "step": "send",
            },
        )

        self.assertRedirects(response, reverse("cms:newsletter"))
        broadcast = NewsletterBroadcast.objects.get()
        self.assertEqual(broadcast.subject, payload["subject"])
        self.assertEqual(broadcast.body, payload["body"])
        self.assertEqual(broadcast.status, NewsletterBroadcast.Status.QUEUED)
        self.assertEqual(
            NewsletterBroadcastRecipient.objects.filter(broadcast=broadcast).count(),
            1,
        )

        call_command("send_newsletter_broadcasts", broadcast_id=broadcast.pk)

        broadcast.refresh_from_db()
        self.assertEqual(broadcast.status, NewsletterBroadcast.Status.COMPLETED)
        self.assertEqual(broadcast.sent_count, 1)
        log = NotificationLog.objects.get(recipient=self.subscriber.email)
        self.assertEqual(log.status, NotificationLog.Status.SENT)
        self.assertEqual(log.subject, payload["subject"])
        self.assertIn(payload["body"], log.body)
        self.assertIn(str(self.subscriber.unsubscribe_token), log.body)
        self.assertIn("/newsletter/unsubscribe/", log.body)


class CmsTestimonialConsentTests(TestCase):
    def setUp(self):
        manager = User.objects.create_user(
            email="media@example.com",
            password="StrongPassword1!",
            first_name="Media",
            last_name="Manager",
            role=User.Role.CMS_ADMIN,
        )
        self.client.force_login(manager)
        self.testimonial = Testimonial.objects.create(
            name="Local business owner",
            content="The support was helpful.",
            is_active=False,
            is_featured=False,
        )
        self.url = reverse("cms:testimonials")

    def test_testimonial_cannot_be_published_without_recorded_consent(self):
        response = self.client.post(
            self.url,
            {"action": "toggle", "pk": self.testimonial.pk},
        )

        self.assertRedirects(response, self.url)
        self.testimonial.refresh_from_db()
        self.assertFalse(self.testimonial.is_active)

    def test_revoking_consent_unpublishes_testimonial(self):
        self.client.post(
            self.url,
            {
                "action": "consent",
                "pk": self.testimonial.pk,
                "confirmed": "yes",
            },
        )
        self.testimonial.refresh_from_db()
        self.assertTrue(self.testimonial.consent_confirmed)
        self.assertIsNotNone(self.testimonial.consent_confirmed_at)

        self.client.post(
            self.url,
            {"action": "toggle", "pk": self.testimonial.pk},
        )
        self.testimonial.refresh_from_db()
        self.assertTrue(self.testimonial.is_active)

        self.client.post(
            self.url,
            {
                "action": "consent",
                "pk": self.testimonial.pk,
                "confirmed": "no",
            },
        )
        self.testimonial.refresh_from_db()
        self.assertFalse(self.testimonial.consent_confirmed)
        self.assertIsNone(self.testimonial.consent_confirmed_at)
        self.assertFalse(self.testimonial.is_active)
        self.assertFalse(self.testimonial.is_featured)


class CmsNavigationAccessTests(TestCase):
    def setUp(self):
        self.editor = User.objects.create_user(
            email="navigation-editor@example.com",
            password="StrongPassword1!",
            first_name="Content",
            last_name="Editor",
            role=User.Role.CONTENT_EDITOR,
        )
        self.client.force_login(self.editor)

    def test_sidebar_hides_sections_outside_editors_permissions(self):
        response = self.client.get(reverse("cms:dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aria-label="CMS mobile navigation"')
        self.assertContains(response, 'class="cms-bottom-nav lg:hidden"')
        self.assertContains(response, "hidden lg:flex")
        self.assertContains(response, "mobile-snap-rail--compact")
        self.assertContains(response, reverse("cms:pages"))
        self.assertContains(response, reverse("cms:articles"))
        self.assertNotContains(response, reverse("cms:homepage"))
        self.assertNotContains(response, reverse("cms:navigation"))
        self.assertNotContains(response, reverse("cms:banners"))

    def test_cms_logout_requires_post_and_signs_user_out(self):
        logout_url = reverse("cms:logout")

        self.assertEqual(self.client.get(logout_url).status_code, 405)
        response = self.client.post(logout_url)

        self.assertRedirects(response, reverse("cms:login"))
        self.assertNotIn("_auth_user_id", self.client.session)


class CmsNavigationWorkflowTests(TestCase):
    def setUp(self):
        manager = User.objects.create_user(
            email="website-manager@example.com",
            password="StrongPassword1!",
            first_name="Website",
            last_name="Manager",
            role=User.Role.WEBSITE_MANAGER,
        )
        self.client.force_login(manager)
        self.menu = NavigationMenu.objects.create(
            name="Main",
            location=NavigationMenu.Location.MAIN,
        )
        self.url = reverse("cms:navigation_items", kwargs={"pk": self.menu.pk})

    def test_menu_item_visibility_and_new_tab_options_are_saved(self):
        response = self.client.post(
            self.url,
            {
                "action": "add_item",
                "label": "External information",
                "url": "https://example.com/info",
                "display_order": "0",
                "desktop_visible": "on",
                "open_in_new_tab": "on",
            },
        )

        self.assertRedirects(response, self.url)
        item = NavigationItem.objects.get(menu=self.menu)
        self.assertTrue(item.desktop_visible)
        self.assertFalse(item.mobile_visible)
        self.assertTrue(item.open_in_new_tab)

    def test_menu_items_can_be_reordered_within_their_level(self):
        first = NavigationItem.objects.create(
            menu=self.menu, label="First", url="/first/", display_order=0
        )
        second = NavigationItem.objects.create(
            menu=self.menu, label="Second", url="/second/", display_order=1
        )

        response = self.client.post(
            self.url,
            {
                "action": "move_item",
                "item_id": str(second.pk),
                "direction": "up",
            },
        )

        self.assertRedirects(response, self.url)
        first.refresh_from_db()
        second.refresh_from_db()
        self.assertEqual(second.display_order, 0)
        self.assertEqual(first.display_order, 1)

    def test_menu_rejects_unsafe_urls(self):
        self.client.post(
            self.url,
            {
                "action": "add_item",
                "label": "Unsafe link",
                "url": "javascript:alert(1)",
                "display_order": "0",
            },
        )

        self.assertFalse(NavigationItem.objects.filter(menu=self.menu).exists())

    def test_existing_menu_item_can_be_edited(self):
        item = NavigationItem.objects.create(
            menu=self.menu,
            label="Old label",
            url="/old/",
        )

        response = self.client.post(
            reverse(
                "cms:navigation_item_edit",
                kwargs={"pk": self.menu.pk, "item_pk": item.pk},
            ),
            {
                "label": "Updated label",
                "url": "/updated/",
                "display_order": "2",
                "desktop_visible": "on",
                "mobile_visible": "on",
            },
        )

        self.assertRedirects(response, self.url)
        item.refresh_from_db()
        self.assertEqual(item.label, "Updated label")
        self.assertEqual(item.url, "/updated/")
        self.assertEqual(item.display_order, 2)

    def test_existing_menu_item_rejects_unsafe_edit_url(self):
        item = NavigationItem.objects.create(
            menu=self.menu,
            label="Safe label",
            url="/safe/",
        )

        response = self.client.post(
            reverse(
                "cms:navigation_item_edit",
                kwargs={"pk": self.menu.pk, "item_pk": item.pk},
            ),
            {
                "label": "Unsafe link",
                "url": "javascript:alert(1)",
                "display_order": "0",
            },
        )

        self.assertEqual(response.status_code, 200)
        item.refresh_from_db()
        self.assertEqual(item.url, "/safe/")


class CmsEditorialEditTests(TestCase):
    def setUp(self):
        manager = User.objects.create_user(
            email="editorial-manager@example.com",
            password="StrongPassword1!",
            first_name="Editorial",
            last_name="Manager",
            role=User.Role.CMS_ADMIN,
        )
        self.client.force_login(manager)

    def test_faq_content_can_be_edited_without_changing_publication_state(self):
        category = FAQCategory.objects.create(name="Applications", slug="applications")
        faq = FAQ.objects.create(
            category=category,
            question="Old question?",
            answer="Old answer.",
            is_published=False,
        )

        response = self.client.post(
            reverse("cms:faq_edit", kwargs={"pk": faq.pk}),
            {
                "question": "Updated question?",
                "answer": "Updated answer.",
                "category": category.pk,
                "display_order": "2",
            },
        )

        self.assertRedirects(response, reverse("cms:faqs"))
        faq.refresh_from_db()
        self.assertEqual(faq.question, "Updated question?")
        self.assertEqual(faq.answer, "Updated answer.")
        self.assertEqual(faq.display_order, 2)
        self.assertFalse(faq.is_published)

    def test_banner_can_be_edited_and_rejects_unsafe_cta(self):
        banner = Banner.objects.create(
            name="Old banner",
            heading="Old heading",
            cta_url="/old/",
        )
        edit_url = reverse("cms:banner_edit", kwargs={"pk": banner.pk})

        response = self.client.post(
            edit_url,
            {
                "name": "Updated banner",
                "heading": "Updated heading",
                "subheading": "Supporting copy",
                "cta_label": "Learn more",
                "cta_url": "javascript:alert(1)",
                "display_order": "1",
                "start_date": "",
                "end_date": "",
            },
        )

        self.assertEqual(response.status_code, 200)
        banner.refresh_from_db()
        self.assertEqual(banner.name, "Old banner")
        self.assertEqual(banner.cta_url, "/old/")

        response = self.client.post(
            edit_url,
            {
                "name": "Updated banner",
                "heading": "Updated heading",
                "subheading": "Supporting copy",
                "cta_label": "Learn more",
                "cta_url": "/learn-more/",
                "display_order": "1",
                "start_date": "",
                "end_date": "",
            },
        )

        self.assertRedirects(response, reverse("cms:banners"))
        banner.refresh_from_db()
        self.assertEqual(banner.name, "Updated banner")
        self.assertEqual(banner.cta_url, "/learn-more/")

    def test_testimonial_content_edit_revokes_consent_and_unpublishes(self):
        testimonial = Testimonial.objects.create(
            name="Customer",
            content="Approved original words.",
            is_active=True,
            is_featured=True,
            consent_confirmed=True,
            consent_confirmed_at=timezone.now(),
        )

        response = self.client.post(
            reverse("cms:testimonial_edit", kwargs={"pk": testimonial.pk}),
            {
                "name": "Customer",
                "title": "",
                "content": "Changed words need renewed approval.",
                "product": "",
                "display_order": "0",
            },
        )

        self.assertRedirects(response, reverse("cms:testimonials"))
        testimonial.refresh_from_db()
        self.assertEqual(testimonial.content, "Changed words need renewed approval.")
        self.assertFalse(testimonial.consent_confirmed)
        self.assertIsNone(testimonial.consent_confirmed_at)
        self.assertFalse(testimonial.is_active)
        self.assertFalse(testimonial.is_featured)


class NewsletterDeliveryCommandTests(TestCase):
    def setUp(self):
        self.subscriber = NewsletterSubscriber.objects.create(
            email="delivery@example.com",
            name="Delivery Subscriber",
        )
        self.broadcast = NewsletterBroadcast.objects.create(
            subject="Delivery update",
            body="A test message.",
        )
        self.recipient = NewsletterBroadcastRecipient.objects.create(
            broadcast=self.broadcast,
            email=self.subscriber.email,
            name=self.subscriber.name,
            unsubscribe_token=self.subscriber.unsubscribe_token,
        )

    @patch(
        "apps.marketing.management.commands.send_newsletter_broadcasts.send_email_notification"
    )
    def test_failed_delivery_can_be_retried_and_then_completes(self, send_email):
        send_email.return_value = SimpleNamespace(
            status=NotificationLog.Status.FAILED,
            error="Temporary mail failure",
        )
        call_command(
            "send_newsletter_broadcasts",
            broadcast_id=self.broadcast.pk,
            max_attempts=2,
        )

        self.recipient.refresh_from_db()
        self.broadcast.refresh_from_db()
        self.assertEqual(self.recipient.status, NewsletterBroadcastRecipient.Status.FAILED)
        self.assertEqual(self.recipient.attempt_count, 1)
        self.assertEqual(self.broadcast.status, NewsletterBroadcast.Status.FAILED)

        send_email.return_value = SimpleNamespace(
            status=NotificationLog.Status.SENT,
            error="",
        )
        call_command(
            "send_newsletter_broadcasts",
            broadcast_id=self.broadcast.pk,
            max_attempts=2,
            retry_failed=True,
        )

        self.recipient.refresh_from_db()
        self.broadcast.refresh_from_db()
        self.assertEqual(self.recipient.status, NewsletterBroadcastRecipient.Status.SENT)
        self.assertEqual(self.recipient.attempt_count, 2)
        self.assertEqual(self.broadcast.status, NewsletterBroadcast.Status.COMPLETED)

    @patch(
        "apps.marketing.management.commands.send_newsletter_broadcasts.send_email_notification"
    )
    def test_unsubscribed_recipient_is_skipped(self, send_email):
        self.subscriber.is_active = False
        self.subscriber.save(update_fields=["is_active"])

        call_command(
            "send_newsletter_broadcasts",
            broadcast_id=self.broadcast.pk,
        )

        self.recipient.refresh_from_db()
        self.broadcast.refresh_from_db()
        self.assertEqual(self.recipient.status, NewsletterBroadcastRecipient.Status.SKIPPED)
        self.assertEqual(self.broadcast.skipped_count, 1)
        send_email.assert_not_called()

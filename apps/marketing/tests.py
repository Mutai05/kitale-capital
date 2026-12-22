from datetime import timedelta

from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.notifications.models import NotificationLog

from .models import Campaign, NewsletterSubscriber, Testimonial


class CampaignApprovalWorkflowTests(TestCase):
    def setUp(self):
        self.marketing_manager = User.objects.create_user(
            email="marketer@example.com",
            password="StrongPassword1!",
            first_name="Marketing",
            last_name="Manager",
            role=User.Role.MARKETING_MANAGER,
        )
        self.reviewer = User.objects.create_user(
            email="reviewer@example.com",
            password="StrongPassword1!",
            first_name="System",
            last_name="Reviewer",
            role=User.Role.SYSTEM_ADMIN,
        )
        start = timezone.localtime(timezone.now() - timedelta(hours=1))
        end = timezone.localtime(timezone.now() + timedelta(days=2))
        self.campaign_data = {
            "name": "Business finance information",
            "description": "Information for local businesses.",
            "product": "",
            "promotional_copy": "Learn about our published business financing options.",
            "start_at": start.strftime("%Y-%m-%dT%H:%M"),
            "end_at": end.strftime("%Y-%m-%dT%H:%M"),
            "landing_page": "/loans/",
            "cta_label": "Explore financing",
            "target_audience": "Business owners",
        }

    def test_campaign_requires_independent_review_before_publication(self):
        self.client.force_login(self.marketing_manager)
        response = self.client.post(
            reverse("administration:campaigns:create"),
            {**self.campaign_data, "action": "submit_for_review"},
        )
        campaign = Campaign.objects.get(name=self.campaign_data["name"])
        detail_url = reverse("administration:campaigns:detail", kwargs={"pk": campaign.pk})
        self.assertRedirects(response, detail_url)
        self.assertEqual(campaign.status, Campaign.Status.PENDING_REVIEW)

        self.client.post(detail_url, {"action": "approve", "review_notes": "Checked."})
        campaign.refresh_from_db()
        self.assertEqual(campaign.status, Campaign.Status.PENDING_REVIEW)

        self.client.force_login(self.reviewer)
        response = self.client.post(
            detail_url,
            {"action": "approve", "review_notes": "Promotional copy reviewed."},
        )
        self.assertRedirects(response, detail_url)
        campaign.refresh_from_db()
        self.assertEqual(campaign.status, Campaign.Status.APPROVED)
        self.assertEqual(campaign.reviewed_by, self.reviewer)

        response = self.client.post(detail_url, {"action": "publish"})
        self.assertRedirects(response, detail_url)
        campaign.refresh_from_db()
        self.assertEqual(campaign.status, Campaign.Status.PUBLISHED)
        public_response = self.client.get(reverse("core:home"))
        self.assertNotContains(public_response, campaign.name)
        self.assertEqual(self.client.get("/campaigns/").status_code, 404)

    def test_campaign_landing_page_is_removed(self):
        response = self.client.get("/campaigns/")

        self.assertEqual(response.status_code, 404)

    def test_campaign_rejects_invalid_date_range_and_unsafe_landing_page(self):
        self.client.force_login(self.marketing_manager)
        response = self.client.post(
            reverse("administration:campaigns:create"),
            {
                **self.campaign_data,
                "start_at": self.campaign_data["end_at"],
                "end_at": self.campaign_data["start_at"],
                "landing_page": "javascript:alert(1)",
                "action": "save",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Campaign.objects.count(), 0)
        self.assertContains(response, "end date must be after")
        self.assertContains(response, "safe site path")


class TestimonialDirectoryTests(TestCase):
    def test_directory_shows_only_active_stories_with_confirmed_consent(self):
        Testimonial.objects.create(
            name="Approved customer",
            content="The published story.",
            is_active=True,
            consent_confirmed=True,
        )
        Testimonial.objects.create(
            name="Unconfirmed customer",
            content="This story is not approved for public display.",
            is_active=True,
            consent_confirmed=False,
        )
        Testimonial.objects.create(
            name="Inactive customer",
            content="This story is no longer active.",
            is_active=False,
            consent_confirmed=True,
        )

        response = self.client.get(reverse("marketing:testimonials"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Approved customer")
        self.assertContains(response, "The published story.")
        self.assertNotContains(response, "Unconfirmed customer")
        self.assertNotContains(response, "Inactive customer")

    def test_directory_has_a_helpful_state_when_no_stories_are_approved(self):
        response = self.client.get(reverse("marketing:testimonials"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No customer stories are published yet.")
        self.assertContains(response, reverse("products:pricing"))


class NewsletterSuppressionTests(TestCase):
    def setUp(self):
        cache.clear()
        self.subscriber = NewsletterSubscriber.objects.create(
            email="newsletter@example.com",
            name="Newsletter Subscriber",
        )

    def test_unsubscribe_requires_confirmation_then_suppresses_marketing(self):
        url = reverse(
            "core:newsletter_unsubscribe",
            kwargs={"token": self.subscriber.unsubscribe_token},
        )
        confirmation = self.client.get(url)
        self.assertEqual(confirmation.status_code, 200)
        self.subscriber.refresh_from_db()
        self.assertTrue(self.subscriber.is_active)

        response = self.client.post(url)
        self.assertEqual(response.status_code, 200)
        self.subscriber.refresh_from_db()
        self.assertFalse(self.subscriber.is_active)
        self.assertIsNotNone(self.subscriber.unsubscribed_at)

    def test_explicit_signup_can_reactivate_but_cms_cannot_silently_restore(self):
        self.subscriber.is_active = False
        self.subscriber.save(update_fields=["is_active"])

        response = self.client.post(
            reverse("core:newsletter_subscribe"),
            {"email": self.subscriber.email},
        )

        self.assertRedirects(response, reverse("core:home") + "#newsletter")
        self.subscriber.refresh_from_db()
        self.assertTrue(self.subscriber.is_active)

    def test_standard_form_signup_works_without_htmx_and_normalizes_email(self):
        response = self.client.post(
            reverse("core:newsletter_subscribe"),
            {"email": "  Reader@Example.com  "},
        )

        self.assertRedirects(response, reverse("core:home") + "#newsletter")
        self.assertTrue(
            NewsletterSubscriber.objects.filter(email="reader@example.com").exists()
        )

    def test_invalid_email_returns_form_feedback_in_standard_and_htmx_requests(self):
        response = self.client.post(
            reverse("core:newsletter_subscribe"),
            {"email": "not-an-email"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("core:home") + "#newsletter")
        self.assertContains(
            self.client.get(reverse("core:home")),
            "Please enter a valid email address.",
        )
        self.assertEqual(NewsletterSubscriber.objects.count(), 1)

        response = self.client.post(
            reverse("core:newsletter_subscribe"),
            {"email": "not-an-email"},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'role="alert"')
        self.assertContains(response, "Please enter a valid email address.")
        self.assertEqual(NewsletterSubscriber.objects.count(), 1)

    def test_newsletter_send_excludes_unsubscribed_addresses(self):
        manager = User.objects.create_user(
            email="cms-admin@example.com",
            password="StrongPassword1!",
            first_name="CMS",
            last_name="Admin",
            role=User.Role.CMS_ADMIN,
        )
        self.client.force_login(manager)
        self.subscriber.is_active = False
        self.subscriber.save(update_fields=["is_active"])

        response = self.client.post(
            reverse("cms:newsletter_send"),
            {
                "subject": "Finance education",
                "body": "Read our new guide.",
                "step": "send",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            NotificationLog.objects.filter(recipient=self.subscriber.email).exists()
        )

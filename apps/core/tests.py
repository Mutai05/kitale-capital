"""
Core service tests — transaction-safe reference generation.
"""

from django.test import TestCase
from django.urls import reverse
from decimal import Decimal as D
from django.utils import timezone
from datetime import timedelta

from apps.applications.models import LoanApplication
from apps.customers.models import Customer
from apps.marketing.models import Banner, Testimonial
from apps.pages.models import Page
from apps.products.models import Product, ProductCategory
from apps.support.models import SupportTicket
from apps.contact.models import ContactEnquiry
from .context_processors import _menu_items
from .models import HomepageSection, NavigationItem, NavigationMenu
from .services import generate_reference
from django.core.cache import cache
from django.test import RequestFactory, override_settings
from .ratelimit import rate_limit, _ip
import os
import tempfile
import time
from django.core.management import call_command
from django.conf import settings


class ReferenceGenerationTests(TestCase):
    def test_application_reference_format(self):
        ref = generate_reference("KC-APP", LoanApplication)
        self.assertTrue(ref.startswith("KC-APP-"))
        self.assertRegex(ref, r"^KC-APP-\d{4}-\d{6}$")

    def test_customer_reference_uses_customer_number_field(self):
        ref = generate_reference("KC-CUS", Customer, field_name="customer_number", with_year=False)
        self.assertRegex(ref, r"^KC-CUS-\d{6}$")

    def test_sequences_increment(self):
        first = generate_reference("KC-APP", LoanApplication)
        LoanApplication(reference=first, first_name="Seq", last_name="Test",
                        phone="0700000001", requested_amount=D("1000")).save()
        second = generate_reference("KC-APP", LoanApplication)
        self.assertNotEqual(first, second)
        self.assertEqual(int(first.split("-")[-1]) + 1, int(second.split("-")[-1]))

    def test_prefixes_do_not_collide_across_models(self):
        app_ref = generate_reference("KC-APP", LoanApplication)
        tkt_ref = generate_reference("KC-TKT", SupportTicket)
        enq_ref = generate_reference("KC-ENQ", ContactEnquiry)
        self.assertTrue(tkt_ref.startswith("KC-TKT-"))
        self.assertTrue(enq_ref.startswith("KC-ENQ-"))
        self.assertTrue(app_ref.startswith("KC-APP-"))


class RateLimitTests(TestCase):
    def setUp(self):
        cache.clear()
        self.factory = RequestFactory()

    @override_settings(TRUSTED_PROXY_IPS={"10.0.0.1"})
    def test_trusted_proxy_uses_forwarded_address(self):
        request = self.factory.get("/", HTTP_X_FORWARDED_FOR="197.1.2.3", REMOTE_ADDR="10.0.0.1")
        self.assertEqual(_ip(request), "197.1.2.3")

    @override_settings(TRUSTED_PROXY_IPS=set())
    def test_untrusted_proxy_uses_remote_address(self):
        request = self.factory.get("/", HTTP_X_FORWARDED_FOR="197.1.2.3", REMOTE_ADDR="10.0.0.1")
        self.assertEqual(_ip(request), "10.0.0.1")

    def test_limit_rejects_requests_over_limit(self):
        request = self.factory.get("/", REMOTE_ADDR="127.0.0.8")
        self.assertFalse(rate_limit(request, "test", limit=2, window=60))
        self.assertFalse(rate_limit(request, "test", limit=2, window=60))
        self.assertTrue(rate_limit(request, "test", limit=2, window=60))


class WizardDocumentCleanupTests(TestCase):
    def test_cleanup_removes_only_expired_wizard_files(self):
        with tempfile.TemporaryDirectory() as private_root:
            wizard_dir = os.path.join(private_root, "wizard")
            os.makedirs(wizard_dir)
            old_path = os.path.join(wizard_dir, "old.pdf")
            new_path = os.path.join(wizard_dir, "new.pdf")
            with open(old_path, "wb") as handle:
                handle.write(b"old")
            with open(new_path, "wb") as handle:
                handle.write(b"new")
            old_time = time.time() - (48 * 3600)
            os.utime(old_path, (old_time, old_time))

            with self.settings(PRIVATE_STORAGE_ROOT=private_root):
                call_command("cleanup_wizard_documents", hours=24)

            self.assertFalse(os.path.exists(old_path))
            self.assertTrue(os.path.exists(new_path))


class PublicInformationPageTests(TestCase):
    def test_mobile_navigation_has_a_no_javascript_fallback(self):
        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<noscript>")
        self.assertContains(response, 'aria-label="Primary navigation"')
        self.assertContains(response, reverse("applications:start"))

    def test_homepage_metadata_uses_path_canonical_and_social_fallbacks(self):
        response = self.client.get(reverse("core:home"), {"utm_source": "campaign"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            '<link rel="canonical" href="http://localhost:8000/" />',
            html=True,
        )
        self.assertContains(
            response,
            '<meta property="og:title" content="Kitale Capital | Your Financial Growth Partner" />',
            html=True,
        )
        self.assertContains(
            response,
            '<meta name="twitter:card" content="summary_large_image" />',
            html=True,
        )
        self.assertContains(
            response,
            "http://localhost:8000/static/images/microfinance-advisory.svg",
        )

    def test_canonical_metadata_uses_configured_site_url_not_request_host(self):
        with self.settings(SITE_URL="https://www.kitalecapital.co.ke/"):
            response = self.client.get(reverse("core:home"), HTTP_HOST="testserver")

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            '<link rel="canonical" href="https://www.kitalecapital.co.ke/" />',
            html=True,
        )
        self.assertContains(
            response,
            "https://www.kitalecapital.co.ke/static/images/microfinance-advisory.svg",
        )

    def test_homepage_describes_calculator_as_a_link_to_an_estimate(self):
        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Estimate before you apply")
        self.assertContains(response, 'class="text-3xl md:text-4xl font-bold mb-4 text-white">Estimate Your Repayment</h2>')
        self.assertContains(response, reverse("calculators:calculator"))
        self.assertNotContains(response, "Quick Calculator")

    def test_homepage_renders_screenshot_inspired_sections_with_working_routes(self):
        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="home-hero-panel home-hero-panel--home"')
        self.assertContains(response, 'class="home-hero-benefits')
        self.assertContains(response, 'class="home-hero-feature-card')
        self.assertContains(response, "Useful tools for your next step")
        self.assertContains(response, reverse("products:list"))
        self.assertContains(response, reverse("branches:list"))
        self.assertContains(response, 'class="home-feature-band')
        self.assertContains(response, 'class="site-footer-card')

    def test_homepage_uses_horizontal_rails_for_dense_mobile_content(self):
        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'class="mobile-snap-rail sm:grid sm:grid-cols-2 sm:gap-3 xl:grid-cols-4"',
        )
        self.assertContains(
            response,
            'class="home-steps-grid mobile-snap-rail sm:grid sm:grid-cols-2 sm:gap-4 lg:grid-cols-4 lg:gap-5"',
        )
        self.assertContains(response, "mobile-snap-rail--inset")
        self.assertContains(response, "md:grid-cols-[1.05fr_0.95fr]")
        for label in (
            "Understand your options",
            "Plan with clarity",
            "Get answers",
            "Talk to our team",
            "Explore Products",
            "Check Eligibility",
            "Submit Enquiry",
            "Get Follow-up",
        ):
            with self.subTest(label=label):
                self.assertContains(response, label)

    def test_about_page_renders_local_illustration(self):
        response = self.client.get(reverse("core:about"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "About Kitale Capital")
        self.assertContains(response, "Illustrative image")
        self.assertContains(
            response,
            "Illustration of a Kenyan small-business owner reviewing a plan with a financial adviser",
        )
        self.assertContains(response, "Our vision, mission and values")
        self.assertContains(response, 'class="about-statement-card')
        self.assertContains(response, "Explore, understand, then decide.")
        self.assertContains(response, reverse("calculators:calculator"))
        self.assertContains(response, reverse("support:support"))

    def test_about_page_pairs_published_story_with_practical_routes(self):
        Page.objects.create(
            title="About Kitale Capital",
            slug="about",
            introduction="Learn how to explore our published information.",
            content="Our company story, reviewed and approved for publication.",
            status=Page.Status.PUBLISHED,
        )

        response = self.client.get(reverse("core:about"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Our story")
        self.assertContains(response, "about-story-layout")
        self.assertContains(response, "Our company story, reviewed and approved for publication.")
        self.assertContains(response, "Finance should make progress more possible.")
        self.assertContains(response, "Businesses and entrepreneurs")
        self.assertContains(response, "Explore, understand, then decide.")
        self.assertContains(response, reverse("products:list"))
        self.assertContains(response, reverse("calculators:calculator"))
        self.assertContains(response, reverse("support:support"))

    def test_about_page_has_a_recovery_state_when_published_story_is_empty(self):
        Page.objects.create(
            title="About Kitale Capital",
            slug="about",
            status=Page.Status.PUBLISHED,
        )

        response = self.client.get(reverse("core:about"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A little more about how we work")
        self.assertContains(response, reverse("contact:contact"))
        self.assertContains(response, "Explore, understand, then decide.")

    def test_corporate_responsibility_page_is_hidden_even_if_cms_content_exists(self):
        Page.objects.create(
            title="Corporate responsibility",
            slug="corporate-responsibility",
            status=Page.Status.PUBLISHED,
        )

        response = self.client.get("/corporate-responsibility/")

        self.assertEqual(response.status_code, 404)

    def test_how_to_apply_page_renders_steps_and_working_actions(self):
        response = self.client.get(reverse("core:how_to_apply"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "home-hero-panel")
        self.assertContains(response, "Your application, step by step")
        self.assertContains(response, reverse("calculators:calculator"))
        self.assertContains(response, reverse("products:pricing"))
        self.assertContains(response, reverse("contact:contact"))


class HomepageCmsPublishingTests(TestCase):
    def test_homepage_falls_back_to_published_products_when_none_are_featured(self):
        category = ProductCategory.objects.create(name="Business")
        product = Product.objects.create(
            name="Business finance",
            code="BUS-01",
            category=category,
            short_description="Financing information for businesses.",
            description="Review the product details and requirements.",
            minimum_amount=D("10000"),
            maximum_amount=D("50000"),
            minimum_term=3,
            maximum_term=9,
            term_unit=Product.TermUnit.MONTHS,
            interest_type=Product.InterestType.REDUCING,
            status=Product.Status.PUBLISHED,
        )

        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, product.name)
        self.assertContains(response, "Explore a published option")
        self.assertContains(response, "Review product details")
        self.assertContains(response, "KES 10,000 – 50,000")
        self.assertContains(response, "3-9 months")
        self.assertContains(response, "Reducing Balance")
        self.assertContains(response, "Review each product’s full terms, fees and requirements")
        self.assertContains(response, f"?category={category.slug}")
        self.assertNotContains(response, "Find the right information before you take your next step.")

    def test_homepage_shows_a_useful_catalogue_fallback_when_no_products_are_published(self):
        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Find the right information before you take your next step.")
        self.assertContains(response, reverse("products:list"))
        self.assertContains(response, reverse("contact:contact"))

    def test_homepage_renders_current_banners_and_consented_testimonials_only(self):
        now = timezone.now()
        Banner.objects.create(
            name="Current offer",
            heading="A current offer",
            cta_label="Learn more",
            cta_url="/loans/",
            start_date=now - timedelta(days=1),
            end_date=now + timedelta(days=1),
        )
        Banner.objects.create(
            name="Future offer",
            heading="A future offer",
            start_date=now + timedelta(days=1),
        )
        Testimonial.objects.create(
            name="Consenting customer",
            content="The team helped me understand my options.",
            is_active=True,
            is_featured=True,
            consent_confirmed=True,
            consent_confirmed_at=now,
        )
        Testimonial.objects.create(
            name="Unconfirmed customer",
            content="This must not appear publicly.",
            is_active=True,
            is_featured=True,
        )

        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A current offer")
        self.assertNotContains(response, "A future offer")
        self.assertContains(response, "Consenting customer")
        self.assertNotContains(response, "Unconfirmed customer")

    def test_disabled_homepage_section_is_not_rendered(self):
        HomepageSection.objects.create(
            key="about",
            heading="Disabled CMS section",
            is_enabled=False,
        )

        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Disabled CMS section")


class PublicNavigationTests(TestCase):
    def test_mobile_app_navigation_exposes_core_public_destinations(self):
        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aria-label="Mobile app navigation"')
        self.assertContains(response, reverse("products:list"))
        self.assertContains(response, reverse("calculators:calculator"))
        self.assertContains(response, reverse("branches:list"))
        self.assertContains(response, reverse("support:support"))

    def test_public_header_keeps_help_and_apply_actions_available(self):
        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="site-topbar')
        self.assertContains(response, 'aria-label="Main navigation"')
        self.assertContains(response, 'aria-label="Open navigation"')
        self.assertContains(response, 'id="mobile-navigation"')
        self.assertContains(response, "Get help")
        self.assertContains(response, reverse("applications:start"))
        self.assertContains(response, 'class="public-bottom-nav lg:hidden"')

    def test_footer_groups_actions_contacts_and_newsletter(self):
        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "footer-cta-heading")
        self.assertContains(response, "Stay informed")
        self.assertContains(response, "Plan &amp; apply")
        self.assertContains(response, "Contact &amp; support")
        self.assertContains(response, reverse("calculators:calculator"))
        self.assertContains(response, reverse("contact:contact"))
        self.assertContains(response, reverse("support:support"))
        self.assertContains(response, reverse("core:newsletter_subscribe"))

    def test_default_navigation_groups_routes_and_omits_unpublished_legal_links(self):
        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item["label"] for item in response.context["nav_items"]],
            ["Home", "About", "Financing", "Resources", "Branches", "Support"],
        )
        self.assertEqual(
            [child["url"] for child in response.context["nav_items"][2]["children"]],
            ["/loans/", "/loans/pricing/", "/loan-calculator/", "/how-to-apply/"],
        )
        self.assertNotContains(response, 'href="/privacy-policy/"')
        self.assertNotContains(response, 'href="/terms-and-conditions/"')
        self.assertContains(response, 'href="/testimonials/"')

    def test_configured_navigation_hides_removed_public_page_links(self):
        menu = NavigationMenu.objects.create(
            name="Main",
            location=NavigationMenu.Location.MAIN,
        )
        NavigationItem.objects.create(
            menu=menu,
            label="Campaigns",
            url="/campaigns/",
        )
        about = NavigationItem.objects.create(
            menu=menu,
            label="About",
            url="/about/",
        )
        NavigationItem.objects.create(
            menu=menu,
            parent=about,
            label="Corporate responsibility",
            url="/corporate-responsibility/",
        )

        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'href="/campaigns/"')
        self.assertNotContains(response, 'href="/corporate-responsibility/"')

    def test_navigation_prefetches_children_without_per_item_queries(self):
        menu = NavigationMenu.objects.create(
            name="Main",
            location=NavigationMenu.Location.MAIN,
        )
        for index in range(3):
            parent = NavigationItem.objects.create(
                menu=menu,
                label=f"Parent {index}",
                url=f"/parent-{index}/",
            )
            NavigationItem.objects.create(
                menu=menu,
                parent=parent,
                label=f"Child {index}",
                url=f"/child-{index}/",
            )

        with self.assertNumQueries(2):
            items = _menu_items(menu)

        self.assertEqual(
            [item["children"][0]["label"] for item in items],
            ["Child 0", "Child 1", "Child 2"],
        )

    def test_navigation_uses_location_and_device_visibility_settings(self):
        main_menu = NavigationMenu.objects.create(
            name="Main",
            location=NavigationMenu.Location.MAIN,
        )
        NavigationItem.objects.create(
            menu=main_menu,
            label="Desktop link",
            url="/desktop/",
            desktop_visible=True,
            mobile_visible=False,
        )
        mobile_menu = NavigationMenu.objects.create(
            name="Mobile",
            location=NavigationMenu.Location.MOBILE,
        )
        NavigationItem.objects.create(
            menu=mobile_menu,
            label="Mobile link",
            url="/mobile/",
            desktop_visible=False,
            mobile_visible=True,
            open_in_new_tab=True,
        )
        footer_menu = NavigationMenu.objects.create(
            name="Footer secondary",
            location=NavigationMenu.Location.FOOTER_SECONDARY,
        )
        NavigationItem.objects.create(
            menu=footer_menu,
            label="Footer-only link",
            url="/footer-only/",
        )

        response = self.client.get(reverse("core:home"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item["label"] for item in response.context["nav_items"]],
            ["Desktop link"],
        )
        self.assertEqual(
            [item["label"] for item in response.context["mobile_nav_items"]],
            ["Mobile link"],
        )
        self.assertEqual(
            [item["label"] for item in response.context["footer_secondary_items"]],
            ["Footer-only link"],
        )
        self.assertContains(response, 'target="_blank" rel="noopener noreferrer"')

from django.test import TestCase
from django.urls import reverse

from .models import FAQ, FAQCategory


class PublicFAQPagesTests(TestCase):
    def setUp(self):
        self.category = FAQCategory.objects.create(name="Applications", slug="applications")
        self.published_faq = FAQ.objects.create(
            category=self.category,
            question="How do I apply?",
            answer="Start with the online application form.",
            is_published=True,
        )
        FAQ.objects.create(
            category=self.category,
            question="Internal review process",
            answer="This answer is not public.",
            is_published=False,
        )

    def test_faq_page_uses_associated_accessible_answer_region(self):
        response = self.client.get(reverse("faqs:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "home-hero-panel")
        self.assertContains(
            response,
            'id="faq-search-indicator" class="htmx-indicator inline-flex items-center gap-1 text-xs text-emerald" aria-hidden="true"',
            html=False,
        )
        self.assertContains(response, '<div id="faq-results" aria-live="polite">', html=False)
        self.assertContains(response, f'id="faq-question-{self.published_faq.pk}"')
        self.assertContains(response, f'aria-labelledby="faq-question-{self.published_faq.pk}"')
        self.assertContains(response, "<details>")
        self.assertContains(response, "<summary")
        self.assertContains(response, "How do I apply?")
        self.assertNotContains(response, "Internal review process")

    def test_search_with_no_matches_shows_a_clear_search_action(self):
        response = self.client.get(reverse("faqs:list"), {"q": "no matching question"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No answers match your search")
        self.assertContains(response, "Clear search")

    def test_empty_faq_catalogue_shows_general_product_and_application_guidance(self):
        FAQ.objects.all().delete()
        FAQCategory.objects.all().delete()

        response = self.client.get(reverse("faqs:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Common questions about getting started")
        self.assertContains(response, "What does the repayment calculator estimate?")
        self.assertContains(response, "Does submitting an application guarantee approval?")
        self.assertContains(response, reverse("products:pricing"))
        self.assertContains(response, reverse("support:complaint"))

    def test_faq_search_returns_published_matches_only(self):
        response = self.client.get(reverse("faqs:search"), {"q": "online application"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "How do I apply?")
        self.assertNotContains(response, "Internal review process")

    def test_faq_search_has_a_standard_get_fallback(self):
        response = self.client.get(reverse("faqs:list"), {"q": "online application"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'method="get"')
        self.assertContains(response, 'class="btn-primary-kit btn btn-sm min-h-11">Search</button>')
        self.assertContains(response, "How do I apply?")
        self.assertNotContains(response, "Internal review process")

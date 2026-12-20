from django.test import TestCase
from django.urls import reverse

from .models import Page


class PublicPageMetadataTests(TestCase):
    def test_cms_page_uses_seo_fields_and_falls_back_to_visible_content(self):
        page = Page.objects.create(
            title="Responsible Finance",
            slug="responsible-finance",
            introduction="Information about making an informed borrowing decision.",
            content="Review the full terms before submitting an enquiry.",
            status=Page.Status.PUBLISHED,
            meta_title="Responsible Finance",
        )

        response = self.client.get(
            reverse("pages:detail", kwargs={"slug": page.slug}) + "?utm_source=email"
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<title>Responsible Finance | Kitale Capital</title>", html=True)
        self.assertContains(
            response,
            '<meta name="description" content="Information about making an informed borrowing decision." />',
            html=True,
        )
        self.assertContains(
            response,
            f'<link rel="canonical" href="http://localhost:8000{reverse("pages:detail", kwargs={"slug": page.slug})}" />',
            html=True,
        )
        self.assertContains(response, "Responsible Finance | Kitale Capital")

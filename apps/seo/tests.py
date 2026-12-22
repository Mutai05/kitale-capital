from django.test import TestCase
from django.test import RequestFactory
from django.urls import reverse

from apps.seo.middleware import RedirectMiddleware
from apps.seo.models import Redirect
from apps.seo.sitemaps import StaticViewSitemap


class RedirectMiddlewareTests(TestCase):
    def setUp(self):
        RedirectMiddleware._rules = None
        self.redirect = Redirect.objects.create(
            from_path="/old-page/",
            to_path="/new-page/",
        )
        self.factory = RequestFactory()

    def tearDown(self):
        RedirectMiddleware._rules = None

    def test_cached_redirect_hit_counter_increments_atomically(self):
        middleware = RedirectMiddleware(lambda request: None)

        for _ in range(3):
            response = middleware.process_request(self.factory.get("/old-page/"))
            self.assertEqual(response.status_code, 301)

        self.redirect.refresh_from_db()
        self.assertEqual(self.redirect.hits, 3)


class PublicSitemapTests(TestCase):
    def test_sitemap_excludes_application_entry_and_includes_public_information_pages(self):
        urls = StaticViewSitemap().items()

        self.assertIn("core:about", urls)
        self.assertIn("core:how_to_apply", urls)
        self.assertIn("products:pricing", urls)
        self.assertIn("marketing:testimonials", urls)
        self.assertNotIn("core:csr", urls)
        self.assertNotIn("applications:start", urls)

    def test_sitemap_is_rendered(self):
        response = self.client.get(reverse("django.contrib.sitemaps.views.sitemap"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<urlset")
        self.assertNotContains(response, "/apply/")

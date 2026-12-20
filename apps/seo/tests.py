from django.test import TestCase
from django.test import RequestFactory

from apps.seo.middleware import RedirectMiddleware
from apps.seo.models import Redirect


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

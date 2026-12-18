"""seo/views.py — robots.txt rendering."""

from django.views.generic import TemplateView
from django.conf import settings


class RobotsTxtView(TemplateView):
    template_name = "seo/robots.txt"
    content_type = "text/plain"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["site_url"] = settings.SITE_URL.rstrip("/")
        return ctx

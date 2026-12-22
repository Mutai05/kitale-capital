from django.views.generic import DetailView
from .models import HIDDEN_PUBLIC_PAGE_SLUGS, Page


class PageDetailView(DetailView):
    template_name = "public/pages/page.html"
    context_object_name = "page"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Page.objects.filter(status=Page.Status.PUBLISHED).exclude(
            slug__in=HIDDEN_PUBLIC_PAGE_SLUGS
        )

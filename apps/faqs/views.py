from django.views.generic import TemplateView
from django.http import HttpResponse
from django.shortcuts import render
from .models import FAQ, FAQCategory


class FAQListView(TemplateView):
    template_name = "public/faqs/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = FAQCategory.objects.filter(is_active=True).prefetch_related(
            "faqs"
        ).order_by("display_order")
        return ctx


def faq_search(request):
    """HTMX search endpoint."""
    q = request.GET.get("q", "")
    faqs = FAQ.objects.filter(is_published=True)
    if q:
        faqs = faqs.filter(question__icontains=q) | faqs.filter(answer__icontains=q)
    return render(request, "public/faqs/_results.html", {"faqs": faqs, "query": q})

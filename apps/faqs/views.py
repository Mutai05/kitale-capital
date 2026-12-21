from django.views.generic import TemplateView
from django.http import HttpResponse
from django.shortcuts import render
from django.db.models import Prefetch, Q
from .models import FAQ, FAQCategory


class FAQListView(TemplateView):
    template_name = "public/faqs/list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        query = self.request.GET.get("q", "").strip()
        faq_queryset = FAQ.objects.filter(
            is_published=True,
            category__is_active=True,
        ).order_by("display_order")
        if query:
            faq_queryset = faq_queryset.filter(
                Q(question__icontains=query) | Q(answer__icontains=query)
            )
        ctx["categories"] = FAQCategory.objects.filter(is_active=True).prefetch_related(
            Prefetch("faqs", queryset=faq_queryset)
        ).order_by("display_order")
        ctx["faq_count"] = faq_queryset.count()
        ctx["query"] = query
        return ctx


def faq_search(request):
    """HTMX search endpoint."""
    q = request.GET.get("q", "")
    faqs = FAQ.objects.filter(is_published=True, category__is_active=True)
    if q:
        faqs = faqs.filter(question__icontains=q) | faqs.filter(answer__icontains=q)
    return render(request, "public/faqs/_results.html", {"faqs": faqs, "query": q})

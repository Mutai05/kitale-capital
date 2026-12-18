"""branches/views.py"""

from django.views.generic import ListView, DetailView
from .models import Branch


class BranchListView(ListView):
    template_name = "public/branches/list.html"
    context_object_name = "branches"

    def get_queryset(self):
        qs = Branch.objects.filter(is_active=True)
        county = self.request.GET.get("county")
        q = self.request.GET.get("q")
        if county:
            qs = qs.filter(county__iexact=county)
        if q:
            qs = qs.filter(name__icontains=q) | qs.filter(town__icontains=q)
        return qs.order_by("county", "town", "name")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["counties"] = (
            Branch.objects.filter(is_active=True)
            .values_list("county", flat=True)
            .distinct()
            .order_by("county")
        )
        ctx["selected_county"] = self.request.GET.get("county", "")
        ctx["query"] = self.request.GET.get("q", "")
        return ctx


class BranchDetailView(DetailView):
    template_name = "public/branches/detail.html"
    context_object_name = "branch"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Branch.objects.filter(is_active=True).prefetch_related("operating_hours")

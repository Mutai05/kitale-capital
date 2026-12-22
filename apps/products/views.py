"""products/views.py"""

from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404, render
from django.views.generic import ListView, DetailView

from .models import Product, ProductCategory, ProductFee


class ProductPricingView(ListView):
    template_name = "public/products/pricing.html"
    context_object_name = "products"

    def get_queryset(self):
        return (
            Product.objects.filter(status=Product.Status.PUBLISHED)
            .select_related("category")
            .prefetch_related(
                Prefetch(
                    "fees",
                    queryset=ProductFee.objects.filter(is_active=True),
                    to_attr="active_fees",
                )
            )
            .order_by("display_order", "name")
        )


class ProductListView(ListView):
    template_name = "public/products/list.html"
    context_object_name = "products"
    paginate_by = 12

    def get_queryset(self):
        qs = Product.objects.filter(status=Product.Status.PUBLISHED).select_related("category")
        category_slug = self.request.GET.get("category", "").strip()
        customer_type = self.request.GET.get("customer_type", "").strip()
        q = self.request.GET.get("q", "").strip()

        if category_slug:
            qs = qs.filter(category__slug=category_slug)
        if customer_type:
            qs = qs.filter(
                Q(target_customer=customer_type)
                | Q(target_customer=Product.CustomerType.ALL)
            )
        if q:
            qs = qs.filter(
                Q(name__icontains=q)
                | Q(short_description__icontains=q)
                | Q(description__icontains=q)
                | Q(category__name__icontains=q)
            )
        return qs.order_by("display_order", "name")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = (
            ProductCategory.objects.filter(
                is_active=True,
                products__status=Product.Status.PUBLISHED,
            )
            .distinct()
            .order_by("display_order", "name")
        )
        ctx["selected_category"] = self.request.GET.get("category", "")
        ctx["customer_types"] = [
            choice for choice in Product.CustomerType.choices
            if choice[0] != Product.CustomerType.ALL
        ]
        ctx["selected_customer_type"] = self.request.GET.get("customer_type", "")
        ctx["query"] = self.request.GET.get("q", "")
        pagination_params = self.request.GET.copy()
        pagination_params.pop("page", None)
        ctx["pagination_query"] = pagination_params.urlencode()
        return ctx


class ProductDetailView(DetailView):
    template_name = "public/products/detail.html"
    context_object_name = "product"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Product.objects.filter(status=Product.Status.PUBLISHED).select_related("category")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        product = self.get_object()
        ctx["fees"] = product.fees.filter(is_active=True)
        ctx["requirements"] = product.product_requirements.filter(requirement_type="document").order_by("display_order")
        ctx["eligibility"] = product.product_requirements.filter(requirement_type="eligibility").order_by("display_order")
        ctx["faqs"] = product.faqs.filter(is_published=True).order_by("display_order")
        ctx["related_products"] = Product.objects.filter(
            status=Product.Status.PUBLISHED,
            category=product.category,
        ).exclude(pk=product.pk).order_by("display_order")[:3]
        return ctx

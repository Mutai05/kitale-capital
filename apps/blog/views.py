from django.views.generic import ListView, DetailView
from .models import Article, ArticleCategory


class ArticleListView(ListView):
    template_name = "public/blog/list.html"
    context_object_name = "articles"
    paginate_by = 9

    def get_queryset(self):
        qs = Article.objects.filter(status=Article.Status.PUBLISHED).select_related("category", "author")
        category_slug = self.request.GET.get("category")
        if category_slug:
            qs = qs.filter(category__slug=category_slug)
            self.featured_article = None
        else:
            self.featured_article = qs.filter(is_featured=True).order_by("-published_at", "-pk").first()
            if self.featured_article:
                qs = qs.exclude(pk=self.featured_article.pk)
        return qs.order_by("-published_at", "-pk")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = ArticleCategory.objects.filter(
            is_active=True,
            articles__status=Article.Status.PUBLISHED,
        ).distinct().order_by("display_order")
        ctx["featured_article"] = self.featured_article
        return ctx


class ArticleDetailView(DetailView):
    template_name = "public/blog/detail.html"
    context_object_name = "article"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Article.objects.filter(status=Article.Status.PUBLISHED).select_related("category", "author")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        article = self.get_object()
        ctx["related_articles"] = Article.objects.filter(
            status=Article.Status.PUBLISHED, category=article.category
        ).exclude(pk=article.pk).order_by("-published_at")[:3]
        return ctx

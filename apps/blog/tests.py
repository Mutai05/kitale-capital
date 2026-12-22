from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Article, ArticleCategory


class PublicArticleViewsTests(TestCase):
    def setUp(self):
        self.category = ArticleCategory.objects.create(
            name="Small Business",
            slug="small-business",
            is_active=True,
        )
        self.other_category = ArticleCategory.objects.create(
            name="Financial Education",
            slug="financial-education",
            is_active=True,
        )
        self.featured_article = Article.objects.create(
            title="Planning for business growth",
            slug="planning-for-business-growth",
            category=self.category,
            summary="A practical guide to planning for sustainable business growth.",
            content="Consider your cash flow and business goals.",
            status=Article.Status.PUBLISHED,
            is_featured=True,
            published_at=timezone.now(),
        )
        self.other_article = Article.objects.create(
            title="Understanding a budget",
            slug="understanding-a-budget",
            category=self.other_category,
            summary="A guide to making a personal budget.",
            content="Start by listing income and expenses.",
            status=Article.Status.PUBLISHED,
            published_at=timezone.now(),
        )

    def test_featured_article_is_promoted_without_duplicating_listing(self):
        response = self.client.get(reverse("blog:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "home-hero-panel")
        self.assertEqual(response.context["featured_article"], self.featured_article)
        self.assertNotIn(self.featured_article, response.context["articles"])
        self.assertContains(response, "Illustrative image")
        self.assertContains(response, self.other_article.title)

    def test_category_filter_hides_featured_slot_and_keeps_only_matching_articles(self):
        response = self.client.get(
            reverse("blog:list"),
            {"category": self.category.slug},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.context["featured_article"])
        self.assertEqual(
            list(response.context["articles"]),
            [self.featured_article],
        )
        self.assertNotContains(response, self.other_article.title)

    def test_unpublished_articles_are_hidden_from_list_and_detail(self):
        draft = Article.objects.create(
            title="Unpublished borrowing guide",
            slug="unpublished-borrowing-guide",
            category=self.category,
            summary="Not public.",
            content="This is still a draft.",
            status=Article.Status.DRAFT,
        )

        listing = self.client.get(reverse("blog:list"))
        detail = self.client.get(reverse("blog:detail", kwargs={"slug": draft.slug}))

        self.assertEqual(detail.status_code, 404)
        self.assertNotContains(listing, draft.title)

    def test_categories_without_published_articles_are_hidden_from_public_filters(self):
        draft_category = ArticleCategory.objects.create(
            name="LOCAL DEMO — Draft Preview",
            slug="local-preview",
            is_active=True,
        )
        Article.objects.create(
            title="Draft-only editorial placeholder",
            slug="draft-only-editorial-placeholder",
            category=draft_category,
            summary="Not public.",
            content="This is still a draft.",
            status=Article.Status.DRAFT,
        )

        response = self.client.get(reverse("blog:list"))

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(draft_category, response.context["categories"])
        self.assertNotContains(response, draft_category.name)

    def test_empty_resource_library_offers_relevant_next_steps(self):
        Article.objects.all().delete()

        response = self.client.get(reverse("blog:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No financial guides are published yet")
        self.assertContains(response, reverse("products:list"))
        self.assertContains(response, reverse("faqs:list"))

    def test_article_metadata_uses_seo_fields_and_canonical_path(self):
        self.featured_article.meta_title = "Business Growth Guide"
        self.featured_article.meta_description = "Plan financing and cash flow for sustainable business growth."
        self.featured_article.save(update_fields=["meta_title", "meta_description"])

        response = self.client.get(
            reverse("blog:detail", kwargs={"slug": self.featured_article.slug}) + "?utm_source=email"
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "home-hero-panel")
        self.assertContains(response, "<title>Business Growth Guide | Kitale Capital</title>", html=True)
        self.assertContains(
            response,
            '<meta property="og:type" content="article" />',
            html=True,
        )
        self.assertContains(
            response,
            '<meta name="description" content="Plan financing and cash flow for sustainable business growth." />',
            html=True,
        )
        self.assertContains(
            response,
            f'<link rel="canonical" href="http://localhost:8000{reverse("blog:detail", kwargs={"slug": self.featured_article.slug})}" />',
            html=True,
        )

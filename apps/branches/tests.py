from django.test import TestCase
from django.urls import reverse

from .models import Branch


class PublicBranchPagesTests(TestCase):
    def setUp(self):
        self.kitale_branch = Branch.objects.create(
            name="Kitale Main Branch",
            code="KTL",
            slug="kitale-main-branch",
            county="Trans Nzoia",
            town="Kitale",
            physical_address="Town Centre",
            telephone="+254700000001",
            latitude="-1.0150",
            longitude="35.0060",
        )
        self.eldoret_branch = Branch.objects.create(
            name="Eldoret Branch",
            code="ELD",
            slug="eldoret-branch",
            county="Uasin Gishu",
            town="Eldoret",
            physical_address="CBD",
        )
        Branch.objects.create(
            name="Closed Branch",
            code="CLS",
            slug="closed-branch",
            county="Kisumu",
            town="Kisumu",
            physical_address="Closed",
            is_active=False,
        )

    def test_branch_directory_search_and_county_filter(self):
        response = self.client.get(
            reverse("branches:list"),
            {"q": "Kitale", "county": "Trans Nzoia"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["branches"]), [self.kitale_branch])
        self.assertContains(response, "home-hero-panel")
        self.assertContains(response, "Kitale Main Branch")
        self.assertNotContains(response, "Eldoret Branch")
        self.assertNotContains(response, "Closed Branch")

    def test_empty_branch_directory_offers_contact_instead_of_a_dead_end(self):
        Branch.objects.all().delete()

        response = self.client.get(reverse("branches:list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Branch information is not currently listed")
        self.assertContains(response, "before travelling")
        self.assertContains(response, reverse("contact:contact"))

    def test_branch_details_keep_contact_and_map_actions(self):
        response = self.client.get(self.kitale_branch.get_absolute_url())

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "home-hero-panel")
        self.assertContains(response, "Open in Google Maps")
        self.assertContains(response, "tel:")
        self.assertContains(response, "aria-label=\"Breadcrumb\"")

"""Seed clearly labelled demo records into a local SQLite development database.

Run with: KC_ALLOW_DEMO_SEED=1 venv/bin/python manage.py shell < scripts/seed_data.py
These published records are for local preview only and must never be copied to
production as actual financial terms, branch details, or customer guidance.
"""

import os
import django
from datetime import timedelta

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
django.setup()

from django.conf import settings
from django.db import connection

if (
    os.environ.get("KC_ALLOW_DEMO_SEED") != "1"
    or not settings.DEBUG
    or connection.vendor != "sqlite"
):
    raise SystemExit(
        "Refusing to seed demo content. Set KC_ALLOW_DEMO_SEED=1 and use a "
        "DEBUG SQLite database for local previews only."
    )

from apps.core.models import (
    HomepageSection,
    NavigationItem,
    NavigationMenu,
    SiteSettings,
)
from apps.core.context_processors import DEFAULT_FOOTER_NAV, DEFAULT_MAIN_NAV
from apps.products.models import (
    ProductCategory,
    Product,
    ProductFee,
    ProductRequirement,
)
from apps.branches.models import Branch
from apps.faqs.models import FAQCategory, FAQ
from apps.blog.models import Article, ArticleCategory
from apps.pages.models import Page
from apps.marketing.models import Banner, Campaign, Testimonial
from django.utils import timezone
from decimal import Decimal

print("Preparing local preview site settings...")
SiteSettings.get()
print("  Existing site settings retained; no contact details were invented.")

print("Seeding managed navigation...")


def seed_menu(location, name, entries):
    menu, _ = NavigationMenu.objects.get_or_create(
        location=location,
        defaults={"name": name, "is_active": True},
    )
    if menu.items.exists():
        return menu

    for order, entry in enumerate(entries, start=1):
        parent, _ = NavigationItem.objects.get_or_create(
            menu=menu,
            parent=None,
            label=entry["label"],
            defaults={
                "url": entry["url"],
                "display_order": order,
                "is_active": True,
            },
        )
        for child_order, child in enumerate(entry.get("children", []), start=1):
            NavigationItem.objects.get_or_create(
                menu=menu,
                parent=parent,
                label=child["label"],
                defaults={
                    "url": child["url"],
                    "display_order": child_order,
                    "is_active": True,
                },
            )
    return menu


seed_menu(
    NavigationMenu.Location.MAIN,
    "Main Navigation",
    DEFAULT_MAIN_NAV,
)
seed_menu(
    NavigationMenu.Location.FOOTER_PRIMARY,
    "Footer Explore Links",
    DEFAULT_FOOTER_NAV,
)
print("  Main and footer menus are available in the CMS.")

print("Seeding homepage section records...")
homepage_sections = [
    ("hero", "Move your plans forward.", "Explore financing options, review the details, and choose a next step that works for you.", "Explore financing", "/loans/"),
    ("featured_products", "Our Financing Products", "Compare published information and review full requirements before you decide.", "View all products", "/loans/"),
    ("about", "A clearer way to explore your options.", "Product information, planning tools, and support in one place.", "Get to know us", "/about/"),
    ("why_us", "A clearer way to move forward", "Thoughtful information and practical support at each step.", "Explore options", "/loans/"),
    ("how_it_works", "How It Works", "Explore, review, enquire, and speak with an authorised team member.", "Start an enquiry", "/apply/"),
    ("calculator", "Estimate Your Repayment", "Use the calculator for an indicative estimate before you apply.", "Open repayment calculator", "/loan-calculator/"),
    ("branches", "Find a Branch", "Check branch information and ways to get in touch.", "View all branches", "/branches/"),
    ("testimonials", "Stories from our customers", "Customer stories will be added only with documented consent.", "", ""),
    ("resources", "Financial Resources", "Practical financial education and product information.", "Browse all articles", "/resources/"),
    ("faqs", "Frequently Asked Questions", "Answers to common questions about products and applications.", "View all FAQs", "/faqs/"),
    ("final_cta", "Take a thoughtful next step with your finances.", "Explore available options, review the details, or get in touch with our team.", "Explore financing", "/loans/"),
]
for order, (key, heading, subheading, cta_label, cta_url) in enumerate(homepage_sections, start=1):
    HomepageSection.objects.get_or_create(
        key=key,
        defaults={
            "heading": heading,
            "subheading": subheading,
            "cta_label": cta_label,
            "cta_url": cta_url,
            "is_enabled": True,
            "display_order": order,
        },
    )
print(f"  {len(homepage_sections)} homepage section records available.")

print("Seeding draft-only CMS examples...")
preview_category, _ = ArticleCategory.objects.get_or_create(
    slug="local-preview",
    defaults={
        "name": "LOCAL DEMO — Draft Preview",
        "description": "Development-only category for editor workflow testing.",
        "is_active": True,
        "display_order": 999,
    },
)
Article.objects.get_or_create(
    slug="local-editorial-workflow-preview",
    defaults={
        "title": "LOCAL DEMO — Editorial workflow preview",
        "category": preview_category,
        "summary": "Unpublished placeholder for testing article management.",
        "content": (
            "LOCAL DEMO ONLY. This is a draft placeholder, not customer guidance "
            "or a financial recommendation. Replace it with reviewed, approved "
            "editorial content before publication."
        ),
        "status": Article.Status.DRAFT,
        "is_featured": False,
    },
)
Article.objects.get_or_create(
    slug="local-demo-financing-review-checklist",
    defaults={
        "title": "LOCAL DEMO — A checklist for reviewing financing information",
        "category": preview_category,
        "summary": (
            "A general preview checklist for comparing written terms and "
            "preparing questions before making a decision."
        ),
        "content": (
            "LOCAL DEMO ONLY — general information, not a product offer or "
            "personalised financial advice.\n\n"
            "When reviewing a financing option, read the current written terms "
            "and ask for anything unclear to be explained. Useful topics to "
            "check include the amount, repayment period and schedule; how the "
            "interest is calculated; all upfront and ongoing fees; charges for "
            "late payment or early repayment; and the total amount payable "
            "under the stated assumptions.\n\n"
            "Check which documents are required for the specific product and "
            "how they should be submitted securely. A calculator result or "
            "initial enquiry is only an estimate and does not mean an "
            "application has been approved.\n\n"
            "This sample article must be replaced with owner-reviewed "
            "educational content before publication outside this local preview."
        ),
        "status": Article.Status.PUBLISHED,
        "is_featured": True,
    },
)
Page.objects.get_or_create(
    slug="local-cms-workflow-preview",
    defaults={
        "title": "LOCAL DEMO — CMS page workflow preview",
        "introduction": "Unpublished placeholder for testing page management.",
        "content": (
            "LOCAL DEMO ONLY. No company, legal, product, or customer claims are "
            "made on this draft. Replace it with owner-approved content before "
            "publication."
        ),
        "status": Page.Status.DRAFT,
    },
)
Page.objects.get_or_create(
    slug="privacy-policy",
    defaults={
        "title": "LOCAL DEMO — Privacy Notice Placeholder",
        "introduction": "This page is not an approved privacy notice.",
        "content": (
            "LOCAL DEVELOPMENT PREVIEW ONLY. This is not a privacy policy and "
            "does not explain how real customer data is processed. Do not enter "
            "real personal information in this preview. Replace this page with "
            "owner- and legal-approved privacy information before production."
        ),
        "status": Page.Status.PUBLISHED,
    },
)
Banner.objects.get_or_create(
    name="LOCAL DEMO — inactive banner workflow preview",
    defaults={
        "heading": "Preview-only banner",
        "subheading": "Inactive local record; not an offer or public announcement.",
        "is_active": False,
        "display_order": 999,
    },
)
now = timezone.now()
Campaign.objects.get_or_create(
    name="LOCAL DEMO — campaign workflow preview",
    defaults={
        "description": "Unpublished record for testing the campaign editor.",
        "promotional_copy": (
            "LOCAL DEMO ONLY — no promotion, discount, or loan offer exists. "
            "Replace with approved campaign content before publication."
        ),
        "start_at": now,
        "end_at": now + timedelta(days=7),
        "landing_page": "/campaigns/",
        "cta_label": "Preview only",
        "status": Campaign.Status.DRAFT,
    },
)
Testimonial.objects.get_or_create(
    name="LOCAL DEMO PLACEHOLDER — no customer",
    defaults={
        "title": "Inactive — consent required",
        "content": (
            "Placeholder only. No customer statement or consent has been provided. "
            "Do not publish or present this as a testimonial."
        ),
        "is_active": False,
        "is_featured": False,
        "consent_confirmed": False,
    },
)
print("  Draft or inactive workflow examples are not shown on public pages.")

print("Seeding product categories...")
categories = [
    ("Personal Financing", "personal-financing", "💰", 1),
    ("Salary Financing", "salary-financing", "💼", 2),
    ("Asset Financing", "asset-financing", "🚗", 3),
    ("Business Financing", "business-financing", "🏢", 4),
    ("Property Financing", "property-financing", "🏠", 5),
    ("Agricultural Financing", "agricultural-financing", "🌾", 6),
    ("Import Financing", "import-financing", "🚢", 7),
    ("Insurance Financing", "insurance-financing", "🛡️", 8),
]
cat_map = {}
for name, slug, icon, order in categories:
    cat, _ = ProductCategory.objects.get_or_create(
        slug=f"demo-{slug}",
        defaults={
            "name": f"DEMO — {name}",
            "icon": icon,
            "display_order": order,
        },
    )
    cat_map[slug] = cat
print(f"  {len(categories)} categories seeded.")

print("Seeding products...")
products_data = [
    {
        "name": "Check Off Loan",
        "slug": "check-off-loan",
        "code": "COL-001",
        "category": cat_map["salary-financing"],
        "short_description": "Flexible financing for civil servants, TSC members and institutional employees with salary deduction repayment.",
        "description": "The Check Off Loan is designed for civil servants, TSC members, and employees of approved institutions. Repayments are deducted directly from your monthly salary, making it one of the most convenient financing options available.",
        "minimum_amount": Decimal("5000"),
        "maximum_amount": Decimal("2000000"),
        "minimum_term": 3,
        "maximum_term": 120,
        "interest_type": "flat",
        "interest_rate": Decimal("2.50"),
        "target_customer": "salaried",
        "is_featured": True,
        "display_order": 1,
        "status": "published",
    },
    {
        "name": "Logbook Loan",
        "slug": "logbook-loan",
        "code": "LBL-001",
        "category": cat_map["asset-financing"],
        "short_description": "Unlock the value of your motor vehicle. Secure financing using your vehicle logbook as collateral.",
        "description": "The Logbook Loan allows vehicle owners to access financing using their motor vehicle as security. Keep driving your car while you repay.",
        "minimum_amount": Decimal("50000"),
        "maximum_amount": Decimal("5000000"),
        "minimum_term": 3,
        "maximum_term": 60,
        "interest_type": "reducing",
        "interest_rate": Decimal("3.00"),
        "target_customer": "vehicle_owner",
        "is_featured": True,
        "display_order": 2,
        "status": "published",
    },
    {
        "name": "SME Business Loan",
        "slug": "sme-business-loan",
        "code": "SME-001",
        "category": cat_map["business-financing"],
        "short_description": "Working capital and expansion financing for established small and medium-sized enterprises.",
        "description": "Designed for existing business owners seeking capital to expand stock, equipment, or operations.",
        "minimum_amount": Decimal("30000"),
        "maximum_amount": Decimal("2000000"),
        "minimum_term": 3,
        "maximum_term": 24,
        "interest_type": "flat",
        "interest_rate": Decimal("3.50"),
        "target_customer": "business_owner",
        "is_featured": True,
        "display_order": 3,
        "status": "published",
    },
    {
        "name": "Landlord Loan",
        "slug": "landlord-loan",
        "code": "LLD-001",
        "category": cat_map["property-financing"],
        "short_description": "Property-backed financing for landlords and property owners using rental income as security.",
        "description": "The Landlord Loan uses your rental income stream as the basis for securing financing for property improvements, renovation, or working capital.",
        "minimum_amount": Decimal("50000"),
        "maximum_amount": Decimal("2000000"),
        "minimum_term": 3,
        "maximum_term": 18,
        "interest_type": "flat",
        "interest_rate": Decimal("3.00"),
        "target_customer": "property_owner",
        "is_featured": True,
        "display_order": 4,
        "status": "published",
    },
    {
        "name": "Dairy Financing",
        "slug": "dairy-financing",
        "code": "DAF-001",
        "category": cat_map["agricultural-financing"],
        "short_description": "Dedicated financing for dairy farmers covering livestock, equipment, and working capital needs.",
        "description": "Agricultural financing designed specifically for dairy farmers, covering purchase of livestock, milking equipment, feed, and working capital.",
        "minimum_amount": Decimal("20000"),
        "maximum_amount": Decimal("1000000"),
        "minimum_term": 6,
        "maximum_term": 24,
        "interest_type": "flat",
        "interest_rate": Decimal("2.75"),
        "target_customer": "farmer",
        "is_featured": False,
        "display_order": 5,
        "status": "published",
    },
]
for pd in products_data:
    pd["name"] = f"DEMO — {pd['name']}"
    pd["slug"] = f"demo-{pd['slug']}"
    pd["code"] = f"DEMO-{pd['code']}"
    pd["short_description"] = (
        "LOCAL DEMO ONLY — not a current product or offer. "
        + pd["short_description"]
    )
    pd["description"] = (
        "LOCAL DEMO CONTENT — all terms below are illustrative and must be "
        "replaced with approved product information before publication.\n\n"
        + pd["description"]
    )
    p, created = Product.objects.get_or_create(slug=pd["slug"], defaults=pd)
    if created:
        print(f"  Created product: {p.name}")
    ProductFee.objects.get_or_create(
        product=p,
        name="DEMO sample upfront fee — not a real charge",
        defaults={
            "fee_type": ProductFee.FeeType.FIXED,
            "amount": Decimal("250.00"),
            "is_upfront": True,
            "is_active": True,
        },
    )
    ProductFee.objects.get_or_create(
        product=p,
        name="DEMO sample instalment fee — not a real charge",
        defaults={
            "fee_type": ProductFee.FeeType.PERCENTAGE,
            "amount": Decimal("1.00"),
            "is_upfront": False,
            "is_active": True,
        },
    )
    ProductRequirement.objects.get_or_create(
        product=p,
        requirement_type=ProductRequirement.RequirementType.ELIGIBILITY,
        description="DEMO ONLY — replace with approved eligibility criteria.",
    )
    ProductRequirement.objects.get_or_create(
        product=p,
        requirement_type=ProductRequirement.RequirementType.DOCUMENT,
        description="DEMO ONLY — replace with approved document requirements.",
    )
print(f"  Products seeded.")

print("Seeding branches...")
branches_data = [
    {"name": "Kitale Main Branch", "code": "KIT-001", "county": "Trans Nzoia", "town": "Kitale", "physical_address": "DEMO ONLY — replace with a verified branch address.", "is_active": True, "is_featured": True, "display_order": 1},
    {"name": "Eldoret Branch", "code": "ELD-001", "county": "Uasin Gishu", "town": "Eldoret", "physical_address": "DEMO ONLY — replace with a verified branch address.", "is_active": True, "is_featured": True, "display_order": 2},
    {"name": "Nairobi CBD Branch", "code": "NBI-001", "county": "Nairobi", "town": "Nairobi", "physical_address": "DEMO ONLY — replace with a verified branch address.", "is_active": True, "is_featured": True, "display_order": 3},
    {"name": "Kisumu Branch", "code": "KIS-001", "county": "Kisumu", "town": "Kisumu", "physical_address": "DEMO ONLY — replace with a verified branch address.", "is_active": True, "is_featured": True, "display_order": 4},
]
for bd in branches_data:
    bd["name"] = f"DEMO — {bd['name']}"
    bd["code"] = f"DEMO-{bd['code']}"
    b, created = Branch.objects.get_or_create(code=bd["code"], defaults=bd)
    if created:
        print(f"  Created branch: {b.name}")

print("Seeding FAQs...")
faq_cats_data = [
    ("General", "general", 1),
    ("Loan Applications", "loan-applications", 2),
    ("Eligibility", "eligibility", 3),
    ("Interest & Fees", "interest-fees", 4),
    ("Repayment", "repayment", 5),
]
faq_cat_map = {}
for name, slug, order in faq_cats_data:
    fc, _ = FAQCategory.objects.get_or_create(
        slug=f"demo-{slug}",
        defaults={
            "name": f"DEMO — {name}",
            "display_order": order,
        },
    )
    faq_cat_map[slug] = fc

faqs_data = [
    ("What types of financing are available?", "general"),
    ("How do I submit an application enquiry?", "loan-applications"),
    ("What eligibility criteria apply?", "eligibility"),
    ("Which documents are required?", "loan-applications"),
    ("How are rates and fees explained?", "interest-fees"),
    ("How can I ask about repayment options?", "repayment"),
]
for question, cat_slug in faqs_data:
    FAQ.objects.get_or_create(
        question=f"DEMO — {question}",
        defaults={
            "answer": (
                "LOCAL DEMO CONTENT ONLY. Replace this placeholder with "
                "verified, approved customer guidance before publication."
            ),
            "category": faq_cat_map[cat_slug],
            "is_featured": True,
            "is_published": True,
        },
    )
print(f"  FAQs seeded.")

print(
    "\nLocal demo content is ready. It is visibly labelled as demo data; "
    "replace it with approved facts before publication."
)

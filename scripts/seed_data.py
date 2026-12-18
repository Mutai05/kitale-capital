"""
scripts/seed_data.py

Seeds initial demo data for local development.
Run with: venv/bin/python manage.py shell < scripts/seed_data.py
"""

import django
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
django.setup()

from apps.core.models import SiteSettings
from apps.products.models import ProductCategory, Product
from apps.branches.models import Branch
from apps.faqs.models import FAQCategory, FAQ
from decimal import Decimal

print("Seeding site settings...")
site = SiteSettings.get()
site.site_name = "Kitale Capital"
site.tagline = "Your Financial Growth Partner"
site.support_phone = "+254 700 000 000"
site.support_email = "info@kitalecapital.co.ke"
site.head_office_address = "Kitale Town, Trans Nzoia County, Kenya"
site.working_hours = "Mon–Fri 8:00am–5:00pm | Sat 8:00am–1:00pm"
site.save()
print("  Site settings saved.")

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
    cat, _ = ProductCategory.objects.get_or_create(slug=slug, defaults={"name": name, "icon": icon, "display_order": order})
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
    p, created = Product.objects.get_or_create(slug=pd["slug"], defaults=pd)
    if created:
        print(f"  Created product: {p.name}")
print(f"  Products seeded.")

print("Seeding branches...")
branches_data = [
    {"name": "Kitale Main Branch", "code": "KIT-001", "county": "Trans Nzoia", "town": "Kitale", "physical_address": "Kitale Town Centre, Bank Street", "telephone": "+254 700 000 001", "email": "kitale@kitalecapital.co.ke", "is_active": True, "is_featured": True, "display_order": 1},
    {"name": "Eldoret Branch", "code": "ELD-001", "county": "Uasin Gishu", "town": "Eldoret", "physical_address": "Uganda Road, Eldoret Town", "telephone": "+254 700 000 002", "email": "eldoret@kitalecapital.co.ke", "is_active": True, "is_featured": True, "display_order": 2},
    {"name": "Nairobi CBD Branch", "code": "NBI-001", "county": "Nairobi", "town": "Nairobi", "physical_address": "Kenyatta Avenue, Nairobi CBD", "telephone": "+254 700 000 003", "email": "nairobi@kitalecapital.co.ke", "is_active": True, "is_featured": True, "display_order": 3},
    {"name": "Kisumu Branch", "code": "KIS-001", "county": "Kisumu", "town": "Kisumu", "physical_address": "Oginga Odinga Street, Kisumu", "telephone": "+254 700 000 004", "email": "kisumu@kitalecapital.co.ke", "is_active": True, "is_featured": True, "display_order": 4},
]
for bd in branches_data:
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
    fc, _ = FAQCategory.objects.get_or_create(slug=slug, defaults={"name": name, "display_order": order})
    faq_cat_map[slug] = fc

faqs_data = [
    ("What types of loans does Kitale Capital offer?", "We offer a range of financing products including salary-based loans, logbook loans, SME business loans, landlord loans, agricultural financing, import financing, and insurance premium financing.", "general", True),
    ("How do I apply for a loan?", "You can apply online through our website, visit any of our branches, or contact our customer support team. Our online application takes just a few minutes to complete.", "loan-applications", True),
    ("Who is eligible for a Check Off Loan?", "Civil servants, TSC employees, and employees of approved institutions whose salaries are deducted at source are eligible.", "eligibility", True),
    ("What documents do I need for a Logbook Loan?", "You will need: original vehicle logbook, national ID, bank statements (3 months), KRA PIN, comprehensive insurance certificate, and cheque leaves.", "loan-applications", True),
    ("How is interest calculated?", "Interest calculation methods vary by product. We use flat-rate, reducing-balance, and other methods depending on the financing type. The applicable method and indicative rate are shown on each product page.", "interest-fees", True),
    ("Can I repay my loan early?", "Yes, early repayment is permitted. Contact our customer support team or visit your nearest branch for the applicable settlement terms.", "repayment", True),
]
for question, answer, cat_slug, is_featured in faqs_data:
    FAQ.objects.get_or_create(
        question=question,
        defaults={"answer": answer, "category": faq_cat_map[cat_slug], "is_featured": is_featured, "is_published": True}
    )
print(f"  FAQs seeded.")

print("\n✅ Seed data complete. Start the server and visit http://localhost:8000")

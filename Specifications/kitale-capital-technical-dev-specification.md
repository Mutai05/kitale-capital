# **KITale Capital – Comprehensive Technical Development Specification**

Project: Corporate Financial Services Website & Digital Lending Platform

Development specification

Django + HTMX

cPanel deployment

**Project name:** Kitale Capital

**Technology stack:**

- Backend: Python Django
- Frontend: Django Templates + HTMX + Alpine.js
- CSS: Tailwind CSS
- Component library: DaisyUI (recommended primary choice)
- Database: MySQL
- Development environment: Local Ubuntu/Linux
- Production environment: cPanel shared hosting with Python Application/Passenger support
- Web server: cPanel-managed Apache with Phusion Passenger
- Static assets: Django staticfiles with WhiteNoise where appropriate
- Production configuration: Environment variables through `.env.production` or cPanel environment settings.

# **PART I – PROJECT OVERVIEW AND VISION**

## **1. Project introduction**

Kitale Capital is a proposed modern financial-services brand and digital lending information platform designed to connect individuals, employees, entrepreneurs, businesses, property owners and other eligible customers with accessible financing solutions.

The platform will serve as the company's primary digital presence, providing a professional corporate website through which prospective customers can discover financial products, understand loan requirements, calculate estimated repayments, submit financing enquiries and connect with customer support.

The website will combine a sophisticated corporate identity with an accessible, mobile-first user experience.

It should take inspiration from the digital presentation and product organisation of established financial-services companies, including Platinum Credit, while maintaining an original Kitale Capital brand identity, content, interface and architecture.

**The objective is not to build a simple brochure website.**

The objective is to build a robust, extensible financial-services platform with a complete content management system, product management, lead management, loan application enquiry workflows, branch management, customer support tools, analytics and administrative controls.

The system should be designed so that additional capabilities, including customer accounts, digital loan processing, loan management and payment integrations, can be introduced without rebuilding the entire platform.

## **2. Project objectives**

The platform must achieve the following:

1. Establish a professional online presence for Kitale Capital.
2. Communicate the company's identity, services, values and financial products.
3. Present individual loan products through dedicated landing pages.
4. Provide interactive loan calculators.
5. Allow prospective borrowers to submit online loan enquiries and applications.
6. Capture, organise and manage prospective customer information.
7. Provide branch discovery and contact information.
8. Offer comprehensive FAQs and financial education content.
9. Provide accessible customer support and enquiry channels.
10. Allow administrators to manage all website content without editing source code.
11. Support search engine optimisation and digital marketing.
12. Provide secure administration, user permissions and audit trails.
13. Support future integrations with SMS, email, WhatsApp and payment services.
14. Provide a reliable local-to-production deployment workflow.
15. Maintain a scalable architecture that can support a future full lending management system.

## **3. Core development philosophy**

The implementation must follow these principles:

- **Django-first architecture:** Business logic, permissions, validation and data management must reside in Django.
- **Server-rendered application:** Use Django Templates rather than introducing an unnecessary frontend framework.
- **Progressive enhancement:** The website must remain usable without relying entirely on JavaScript.
- **HTMX-driven interactions:** Use HTMX for dynamic server-rendered components and asynchronous form submissions.
- **Alpine.js for lightweight interactions:** Dropdowns, mobile menus, modals, toggles and other client-side interface behaviour.
- **Reusable design system:** Develop reusable Django template components.
- **Database-driven content:** Products, branches, FAQs, banners, testimonials and corporate information must be manageable from the CMS.
- **Mobile-first design:** Prioritise usability on smartphones.
- **Security-first development:** Protect personal information and financial enquiry data.
- **Deployment-aware development:** Build locally with the production cPanel environment in mind.
- **Extensibility:** Keep the architecture ready for additional financial and operational modules.

# **PART II – TECHNOLOGY STACK AND ARCHITECTURE**

## **4. Technology stack**

| Layer                 | Technology                    | Responsibility                              |
| --------------------- | ----------------------------- | ------------------------------------------- |
| Backend               | Django                        | Application logic, routing, authentication  |
| Frontend              | Django Templates              | Server-rendered interfaces                  |
| Dynamic requests      | HTMX                          | Partial rendering and asynchronous requests |
| Client interactions   | Alpine.js                     | Lightweight UI interactions                 |
| CSS framework         | Tailwind CSS                  | Layout, styling and responsive design       |
| UI components         | DaisyUI                       | Reusable styled interface components        |
| Database              | MySQL 8.0+                    | Persistent application data                 |
| Image processing      | Pillow                        | Image uploads and processing                |
| Forms                 | Django Forms / ModelForms     | Validation and data handling                |
| Background processing | Management commands initially | Notifications and maintenance jobs          |
| Email                 | SMTP                          | Application and customer notifications      |
| Static files          | Django staticfiles            | CSS, JavaScript and assets                  |
| Production server     | cPanel Passenger              | Django application execution                |
| Version control       | Git                           | Source code management                      |

### **4.1 DaisyUI versus Flowbite**

Use DaisyUI as the primary component library.

[The Official daisyUI Figma Library: Designers and Developers, Finally on the Same Page — daisyUI Tailwind CSS Component UI Library](https://images.openai.com/static-rsc-4/Sp9DXWCNalBUAARfp6H1BBb2U92X8PQ5Yy3dklxp3BcGSykUb7XH6RSAzbOUxyRKS_mtvb_DOd9yst0ebNZ7oIKkfBVy1p0tsrQdJNtb9yhNpmQ9GtKK2LE-Wpi5ECYrFQF5VlY4r-UTqlpgqfY0YvOhGiDXHfshDMQjJuWd-Io?purpose=inline)

**DaisyUI – Recommended**

- Built on Tailwind CSS.
- Semantic component classes.
- Excellent for buttons, cards, forms, navigation and modals.
- Supports themes and design customisation.
- Easy integration with Django templates.
- Minimal JavaScript dependency.

  Primary component system

[Open-source admin dashboard by Flowbite on Dribbble](https://images.openai.com/static-rsc-4/E7ZOIxLLbJUp6a4BBc-94_lmVhMi2IMkwQtlBQBzbIMixrZkKtbW77xyRZRD12P4zeJGn9ja0MqP4Pp-AvBPFIgwJTTlRtrek6U0FrP6XO4W4ZP4ioieXNQRgRxGTyPTZI8BnZ_7tA2aXoJtpiZ3R1U3J-Mj4G3LzFVuYeC1e-8?purpose=inline)

**Flowbite – Optional**

- Useful for more elaborate interactive components.
- Provides dropdowns, date pickers, tooltips and other widgets.
- Can be selectively introduced where DaisyUI is insufficient.
- Avoid importing overlapping components unnecessarily.

Do not mix both libraries indiscriminately. Establish DaisyUI as the default component system and use selected Flowbite components only when they provide a clear functional advantage.

### **4.2 Frontend implementation**

Use the following division of responsibilities:

| Technology       | Usage                                                   |
| ---------------- | ------------------------------------------------------- |
| Tailwind CSS     | Spacing, typography, layout, responsive styling         |
| DaisyUI          | Buttons, cards, badges, alerts, tabs, modals, forms     |
| HTMX             | Dynamic forms, filters, pagination, search, calculators |
| Alpine.js        | Menus, accordions, mobile navigation, toggles           |
| Django Templates | Page structure, layouts, components and rendering       |

Avoid unnecessary React, Vue, Angular or Next.js dependencies.

### **4.3 HTMX implementation standards**

HTMX must be used for interactions that benefit from server-rendered updates.

Examples:

- Loan calculator submissions.
- Product filtering.
- Branch searching.
- FAQ searching.
- Application form validation.
- Contact form submission.
- Newsletter subscription.
- Dynamic pagination.
- Administrative tables.
- Dashboard statistics.
- Application status updates.

Example:

```
<form
    hx-post="{% url 'applications:submit' %}"
    hx-target="#application-response"
    hx-swap="innerHTML"
    hx-indicator="#application-loading"
>
    {% csrf_token %}

    <input
        type="text"
        name="first_name"
        placeholder="First name"
        class="input input-bordered w-full"
        required
    >

    <input
        type="tel"
        name="phone"
        placeholder="Phone number"
        class="input input-bordered w-full"
        required
    >

    <button type="submit" class="btn btn-primary">
        Submit Application
    </button>

    <span id="application-loading" class="htmx-indicator">
        Processing...
    </span>
</form>

<div id="application-response"></div>
```

Django must remain responsible for validation, saving records, permission checks and returning appropriate responses.

### **4.4 Alpine.js implementation standards**

Use Alpine.js for local interface states.

Examples:

- Mobile navigation.
- Mega menus.
- Dropdowns.
- Modal visibility.
- FAQ accordions.
- Cookie consent.
- Mobile application shortcuts.
- Interactive tabs.
- Theme controls.

Do not use Alpine.js to duplicate Django business logic.

# **PART III – SYSTEM ARCHITECTURE AND PROJECT STRUCTURE**

## **5. Application architecture**

Develop Kitale Capital as a modular Django monolith.

This is preferable to microservices for the initial project because it provides:

- Simpler development.
- Easier local testing.
- Reduced deployment complexity.
- Straightforward MySQL integration.
- Easier cPanel hosting.
- Centralised authentication and permissions.
- Reusable application services.
- Easier future expansion.

Each functional area should have its own Django application.

### **5.1 Proposed Django applications**

| Application     | Responsibility                                      |
| --------------- | --------------------------------------------------- |
| `core`          | Shared utilities, homepage and global configuration |
| `pages`         | Static corporate pages and CMS                      |
| `products`      | Loan and financing product catalogue                |
| `calculators`   | Loan calculation engine                             |
| `applications`  | Loan enquiry and application management             |
| `branches`      | Branch directory and locations                      |
| `customers`     | Customer and prospect records                       |
| `contact`       | Contact forms and enquiries                         |
| `support`       | Customer support requests                           |
| `faqs`          | FAQ management                                      |
| `blog`          | Articles and financial education                    |
| `testimonials`  | Customer testimonials                               |
| `marketing`     | Banners, campaigns and promotions                   |
| `notifications` | Email and SMS notifications                         |
| `accounts`      | Staff authentication and access control             |
| `dashboard`     | Administrative dashboard                            |
| `reports`       | Reporting and analytics                             |
| `audit`         | Activity logs and security auditing                 |
| `integrations`  | External service integrations                       |

Each application must have clear ownership of its models, business rules, URLs, forms, views, templates and tests.

### **5.2 Recommended project directory**

Use a clean and maintainable directory structure.

```
kitale-capital/
│
├── manage.py
├── requirements.txt
├── requirements-dev.txt
├── .env.example
├── .gitignore
├── README.md
│
├── config/
│   ├── __init__.py
│   ├── urls.py
│   ├── wsgi.py
│   ├── asgi.py
│   │
│   └── settings/
│       ├── __init__.py
│       ├── base.py
│       ├── development.py
│       └── production.py
│
├── apps/
│   ├── core/
│   ├── pages/
│   ├── products/
│   ├── calculators/
│   ├── applications/
│   ├── customers/
│   ├── branches/
│   ├── contact/
│   ├── support/
│   ├── faqs/
│   ├── blog/
│   ├── testimonials/
│   ├── marketing/
│   ├── notifications/
│   ├── accounts/
│   ├── dashboard/
│   ├── reports/
│   ├── audit/
│   └── integrations/
│
├── templates/
│   ├── base.html
│   ├── public/
│   ├── components/
│   ├── partials/
│   ├── emails/
│   │
│   └── dashboard/
│       ├── base.html
│       ├── components/
│       ├── partials/
│       └── pages/
│
├── static/
│   ├── src/
│   │   ├── css/
│   │   │   └── input.css
│   │   └── js/
│   │       └── main.js
│   │
│   ├── dist/
│   ├── images/
│   ├── icons/
│   └── fonts/
│
├── media/
│   ├── products/
│   ├── branches/
│   ├── banners/
│   ├── blog/
│   ├── testimonials/
│   └── documents/
│
├── scripts/
│   ├── setup_local.sh
│   ├── build_assets.sh
│   ├── check_deployment.sh
│   ├── deploy_production.sh
│   └── backup_database.sh
│
├── tests/
│
└── docs/
    ├── architecture.md
    ├── deployment.md
    ├── database.md
    └── user_guide.md
```

The production environment must keep uploaded customer documents outside publicly served static directories. Prefer private storage with authenticated access.

### **5.3 Settings architecture**

Separate configuration by environment.

`base.py`:

- Installed applications.
- Middleware.
- Templates.
- Database configuration interface.
- Authentication.
- Static files.
- Media configuration.
- Internationalisation.
- Security defaults.

`development.py`:

- Local MySQL or local development database.
- Debug mode.
- Local development hosts.
- Console email backend.
- Development-specific logging.

`production.py`:

- Debug disabled.
- Allowed hosts.
- HTTPS settings.
- Secure cookies.
- Production MySQL credentials.
- SMTP configuration.
- Production static and media paths.
- Error logging.
- Secure secret management.

Never hardcode production credentials, API keys or passwords.

# **PART IV – PUBLIC WEBSITE AND CUSTOMER EXPERIENCE**

## **6. Corporate website design direction**

The public-facing website is the most important customer acquisition component of Kitale Capital.

It must communicate credibility, financial professionalism, transparency, accessibility and trust.

The design should feel like an established financial institution rather than a generic WordPress loan website.

### **6.1 Brand identity**

**Brand:** KITALE CAPITAL

**Suggested brand positioning:**

*Your Financial Growth Partner.*

Alternative messaging:

- Financing Opportunities. Real Possibilities.
- Empowering Your Financial Journey.
- Finance That Moves You Forward.
- Building Possibilities Through Accessible Finance.

The brand should have an original identity. Do not copy Platinum Credit's branding, text, photography or visual assets.

### **6.2 Suggested visual direction**

[Moniepoint Hits Unicorn Status with Massive $250M Series C - Tech In Africa](https://images.openai.com/static-rsc-4/OYnknGSqCGqBu93cLYOAiyuJTbR78NVzKvHPaZ8iOLeLP4eecMa90okJTS2zruhaFGxoWOuDFUD5GBMyRheZXXgofP1wb6OzQRn3oeIciYiWOEzREBeqLfocQYz5gGkDmPiL4r6J490RbsKeGjjMjMHMT6PifHrcdkSNKMnpPv4?purpose=inline)

**Premium corporate identity**

Professional financial-services presentation.

[Browse thousands of Finance Website Design images for design inspiration | Dribbble](https://images.openai.com/static-rsc-4/5F7T2rGhrhqSJBVMwyP45HEfyIkApb85wMrMvKTj9Wn4SokJHHs-hpZCWgCfkjNtKwZeiFtqs_e2njmcBh0YFqQSCS20LuhGGmXa76Gh0MPJkrgL0r3f9rXjmnu6P0g2873nhsFYxqYucAjpr_5uFHYP85Ci7qaCT2Jldxlng2s?purpose=inline)

**Modern fintech experience**

Clear product presentation and conversion-focused layouts.

[Sketch Brahma Technologies](https://images.openai.com/static-rsc-4/rEPxDxgjmD9wX59Spa4ZsGtu-rZay2ZEkgc-sljT31aPeWdwdtttWnSx8wc8UVTjPHaKwJRq810oMeLynK-bgw0G1qvWj1coe1GjR-FrcJrDE4WLEf_If6qU-GGbXsuHsr9ZEyuonkJVSstzUeZBpmqgFqy_30Er2HOUYS3w-DM?purpose=inline)

**Product catalogue**

Distinct financing categories and application actions.

[Nexus Dashboard](https://images.openai.com/static-rsc-4/65AlYJXTz2bgAJoRFfsC2zdQaFL08VPUuZxQ3-BkRHGfGfGlJQrNhmv1XdlWBcGf03pQb8GJ6H3xR8h6CuOL2ejVIdaUZR4VBE22lkdPgOPkjAPdDbFV0sDQ5M3rn04mWaMy44r1EBKOWbRWPgA_7w3evqyNZQw8VrI7jZfgR3M?purpose=inline)

**Administrative interface**

Structured, data-rich management experience.

Suggested starting palette:

| Colour     | Hex       | Usage              |
| ---------- | --------- | ------------------ |
| Deep Navy  | `#10243A` | Primary brand      |
| Royal Blue | `#1D4ED8` | Primary actions    |
| Gold       | `#C9A45C` | Premium accents    |
| Off White  | `#F7F8FA` | Main background    |
| Charcoal   | `#202B38` | Text               |
| White      | `#FFFFFF` | Cards and surfaces |
| Green      | `#15803D` | Success states     |

These are proposed brand colours, not existing corporate brand specifications. They should be centralised in the Tailwind theme so they can be changed easily.

### **6.3 Layout standards**

Desktop:

- Maximum content width: approximately 1,440px.
- Main content width: 1,280–1,360px.
- Consistent 12-column layout.
- Generous but controlled whitespace.
- Consistent section spacing.
- Clearly differentiated content sections.
- Sticky navigation where appropriate.

Mobile:

- Responsive single-column layouts.
- Compact header.
- Accessible mobile navigation.
- Large touch targets.
- Optimised images.
- Readable financial information.
- Sticky application CTA where appropriate.
- Mobile-friendly forms and calculators.

### **6.4 Main public website layout**

The global website layout should consist of:

1. Top information bar.
2. Main navigation.
3. Homepage hero.
4. Product discovery section.
5. Company introduction.
6. Why choose Kitale Capital.
7. How it works.
8. Loan calculator.
9. Featured products.
10. Branch discovery.
11. Customer testimonials, if genuine and authorised.
12. Financial education and latest articles.
13. FAQs.
14. Application CTA.
15. Newsletter subscription.
16. Comprehensive footer.

Do not overcrowd the homepage. Use a clear visual hierarchy and strategically placed calls to action.

## **7. Complete public website page inventory**

All public pages must be database-driven where their content is expected to change.

### **7.1 Homepage**

URL:

`/`

Purpose: Introduce Kitale Capital and direct visitors towards financial products and enquiries.

Sections:

**A. Top bar**

- Customer support telephone.
- Email address.
- Working hours.
- Social media links.
- Optional customer support CTA.

**B. Main navigation**

- Logo.
- Home.
- About Us.
- Loan Products.
- Calculators.
- Branches.
- Resources.
- Contact Us.
- Apply Now.

Loan Products should have a responsive mega menu with product categories.

**C. Hero section**

A premium hero banner containing:

- Main headline.
- Supporting description.
- Apply Now CTA.
- Explore Products CTA.
- Appropriate financial-services imagery.
- Optional promotional message.

The hero must be manageable from the administration dashboard.

**D. Product discovery**

Display featured loan products as cards.

Each card should contain:

- Product image/icon.
- Product name.
- Short description.
- Target customer.
- Indicative loan amount, where approved for publication.
- Learn More link.
- Apply Now link.

**E. Company introduction**

- Brief corporate overview.
- Company mission.
- Company values.
- Learn About Us CTA.

**F. Why choose Kitale Capital**

Possible selling points, subject to actual company policy:

- Convenient application channels.
- Dedicated customer support.
- Transparent product information.
- Flexible financing options.
- Accessible branch network.

Do not publish unsubstantiated claims about approval speed, interest rates or guaranteed disbursement.

**G. How it works**

A visual four-step process:

1. Explore a financing product.
2. Check eligibility and requirements.
3. Submit an application enquiry.
4. Receive follow-up from an authorised Kitale Capital representative.

**H. Loan calculator**

A simplified calculator accessible directly from the homepage.

**I. Branch discovery**

Display selected branches and a View All Branches CTA.

**J. Educational content**

Display recent financial education articles.

**K. FAQs**

Show commonly asked questions with expandable answers.

**L. Final CTA**

A prominent application invitation.

**M. Footer**

Include:

- Corporate information.
- Product links.
- Branches.
- Customer support.
- Legal documents.
- Privacy policy.
- Social media.
- Copyright.
- Company registration or regulatory information, where applicable.

### **7.2 About Us**

URL:

`/about/`

Content:

- Company introduction.
- Background and history.
- Vision.
- Mission.
- Core values.
- Leadership, if approved for publication.
- Corporate approach.
- Community engagement.
- Financial inclusion objectives.

### **7.3 Loan products**

URL:

`/loans/`

This page should provide the complete financing product catalogue.

Features:

- Product categories.
- Search.
- Category filters.
- Featured products.
- Product cards.
- Eligibility highlights.
- Learn More.
- Apply Now.

Suggested product categories:

- Personal Loans.
- Salary-Based Loans.
- Logbook Financing.
- Business Loans.
- SME Financing.
- Asset Financing.
- Property and Landlord Financing.
- Agricultural Financing.
- Insurance Premium Financing.
- Import Financing.
- Working Capital Financing.

These are proposed product categories. Actual products must be configurable by authorised administrators.

### **7.4 Individual product detail pages**

URL pattern:

`/loans/<slug>/`

Example:

`/loans/check-off-loan/`

Every product must have a dedicated, consistent landing page.

**Required sections:**

1. Product hero.
2. Product description.
3. Target customers.
4. Loan purpose.
5. Loan amount range.
6. Repayment duration.
7. Eligibility requirements.
8. Required documentation.
9. Product benefits.
10. Application process.
11. Repayment information.
12. Frequently asked questions.
13. Loan calculator.
14. Related products.
15. Application form CTA.

Product details must come from the database rather than being hardcoded into individual templates.

### **7.5 How to Apply**

URL:

`/how-to-apply/`

Explain:

- How customers identify suitable products.
- Application requirements.
- Supporting documents.
- Enquiry submission.
- Application follow-up.
- Assessment and verification.
- Approval communication.
- Disbursement process, where applicable.

Clearly distinguish a submitted enquiry from an approved loan application.

### **7.6 Loan Calculator**

URL:

`/loan-calculator/`

Provide a central calculator for all supported products.

It should allow users to:

- Select a loan product.
- Enter a requested amount.
- Select a repayment period.
- View estimated instalments.
- View indicative interest.
- View applicable fees.
- View estimated total repayment.

The calculation must respect product-specific configuration.

### **7.7 Branches**

URL:

`/branches/`

Provide a comprehensive branch directory.

Features:

- Branch cards.
- County filters.
- Town filters.
- Search by branch name.
- Telephone numbers.
- Email addresses.
- Physical addresses.
- Operating hours.
- Google Maps directions.
- Branch-specific enquiry links.
- Branch detail pages.

Individual branch URL:

`/branches/<slug>/`

### **7.8 Contact Us**

URL:

`/contact/`

Include:

- Contact details.
- Telephone numbers.
- Email addresses.
- Physical address.
- Contact enquiry form.
- Department selection.
- Branch selection.
- Social media.
- Customer support information.
- Map, where a verified location is available.

### **7.9 FAQs**

URL:

`/faqs/`

Features:

- Searchable FAQs.
- Category filters.
- Expandable questions.
- Related product links.
- Frequently asked questions by category.

Suggested categories:

- General.
- Loan Applications.
- Eligibility.
- Interest and Fees.
- Repayment.
- Logbook Loans.
- Business Financing.
- Customer Support.
- Privacy and Security.

### **7.10 Corporate responsibility**

URL:

`/corporate-responsibility/`

Provide information about:

- Community initiatives.
- Financial literacy.
- Entrepreneurship support.
- Environmental initiatives.
- Corporate social responsibility.

### **7.11 Blog and financial resources**

URLs:

- `/resources/`
- `/resources/<slug>/`

Content categories:

- Financial literacy.
- Personal finance.
- Business growth.
- Entrepreneurship.
- Loan education.
- Agriculture and financing.
- Asset financing.
- Company announcements.

The blog should support rich text, featured images, author profiles, categories, tags, SEO metadata and related articles.

### **7.12 Legal pages**

Create individual CMS-managed pages:

| Page                 | URL                      |
| -------------------- | ------------------------ |
| Privacy Policy       | `/privacy-policy/`       |
| Terms and Conditions | `/terms-and-conditions/` |
| Cookie Policy        | `/cookie-policy/`        |
| Data Protection      | `/data-protection/`      |
| Complaints Procedure | `/complaints/`           |
| Credit Disclosure    | `/credit-disclosure/`    |

These documents must be reviewed and approved against the company's actual operations and regulatory obligations before publication.

# **PART V – CORE BUSINESS MODULES**

## **8. Loan product management system**

The products application will manage the entire financing catalogue.

### **8.1 Product model**

Recommended model fields:

| Field                | Type                 | Description                  |
| -------------------- | -------------------- | ---------------------------- |
| `name`               | CharField            | Product name                 |
| `slug`               | SlugField            | SEO-friendly URL             |
| `code`               | CharField            | Internal product code        |
| `category`           | ForeignKey           | Product category             |
| `short_description`  | TextField            | Card description             |
| `description`        | RichTextField        | Full product description     |
| `minimum_amount`     | DecimalField         | Minimum borrowing amount     |
| `maximum_amount`     | DecimalField         | Maximum borrowing amount     |
| `minimum_term`       | PositiveIntegerField | Minimum duration             |
| `maximum_term`       | PositiveIntegerField | Maximum duration             |
| `term_unit`          | CharField            | Days, weeks or months        |
| `interest_type`      | CharField            | Configured interest method   |
| `interest_rate`      | DecimalField         | Published indicative rate    |
| `calculation_method` | CharField            | Flat, reducing balance, etc. |
| `eligibility`        | RichTextField        | Eligibility details          |
| `requirements`       | RichTextField        | Documentation                |
| `benefits`           | RichTextField        | Product benefits             |
| `featured_image`     | ImageField           | Main product image           |
| `icon`               | CharField            | Product icon                 |
| `is_featured`        | BooleanField         | Homepage promotion           |
| `is_active`          | BooleanField         | Product availability         |
| `display_order`      | PositiveIntegerField | Sorting                      |
| `meta_title`         | CharField            | SEO title                    |
| `meta_description`   | TextField            | SEO description              |

Additional configuration should cover product-specific fees, limits, eligibility rules and disclosure text.

### **8.2 Product management functionality**

Administrators should be able to:

- Create products.
- Edit products.
- Delete or archive products.
- Activate or deactivate products.
- Assign categories.
- Configure loan ranges.
- Configure repayment durations.
- Configure calculator settings.
- Add eligibility requirements.
- Add supporting documents.
- Upload product imagery.
- Feature products.
- Change display order.
- Preview product pages.
- Publish and unpublish products.

### **8.3 Product publishing workflow**

Recommended statuses:

- Draft.
- Pending Review.
- Approved.
- Published.
- Archived.

Financial product terms must not become publicly active merely because an administrator changes a number.

Use an approval workflow for material changes to rates, fees, eligibility or contractual information.

## **9. Loan calculator engine**

The calculator is a major customer-facing functionality.

It must be built as a reusable backend service rather than embedding calculations inside HTML or JavaScript.

### **9.1 Calculator inputs**

- Loan product.
- Loan principal.
- Interest rate.
- Repayment duration.
- Interest calculation method.
- Repayment frequency.
- Fees.
- Insurance charges.
- Other applicable charges.

### **9.2 Supported calculation methods**

Implement the calculation engine so it can support:

1. Flat-rate interest.
2. Reducing-balance interest.
3. Fixed instalment amortisation.
4. Interest-only repayment, where applicable.
5. Bullet repayment, where applicable.

Do not assume every product uses the same interest method.

### **9.3 Example flat-rate calculation**

\\[ I = P \times r \times t \\]

Where:

- \\(I\\) = Total interest.
- \\(P\\) = Principal.
- \\(r\\) = Periodic interest rate.
- \\(t\\) = Number of periods.

Total repayment:

\\[ T = P + I + F \\]

Monthly instalment:

\\[ M = \frac{T}{n} \\]

Where \\(F\\) represents applicable charges and \\(n\\) is the number of instalments.

### **9.4 Example reducing-balance calculation**

\\[ M = P \times \frac{i(1+i)^n}{(1+i)^n-1} \\]

Where:

- \\(P\\) = Principal.
- \\(i\\) = Monthly interest rate.
- \\(n\\) = Number of monthly instalments.

The backend must use `Decimal` arithmetic for monetary calculations. Do not use floating-point calculations for financial amounts.

### **9.5 Calculator output**

Display:

- Requested principal.
- Interest rate and calculation method.
- Repayment period.
- Estimated periodic instalment.
- Total interest.
- Applicable fees.
- Estimated total repayment.
- Important assumptions and exclusions.

Provide an amortisation schedule where relevant.

### **9.6 HTMX calculator interaction**

The user should be able to change the amount and repayment duration and submit the calculator without refreshing the entire page.

Example endpoint:

`POST /calculators/estimate/`

The backend should:

1. Validate the product.
2. Confirm the amount is within permitted limits.
3. Validate the repayment duration.
4. Retrieve the product's current calculator configuration.
5. Calculate the estimate.
6. Return a rendered result partial.

Do not trust client-supplied interest rates, fees or calculation methods.

### **9.7 Financial disclaimer**

Display a clear notice:

> Calculator results are estimates provided for illustrative purposes. Actual loan terms, applicable charges, eligibility and repayment obligations are subject to assessment and the final loan agreement.

## **10. Loan application and enquiry management**

This is one of the most important modules.

The system must capture prospective customers and provide administrators with a complete lead-management interface.

### **10.1 Application channels**

Applications and enquiries may originate from:

- Product landing pages.
- Homepage CTA.
- Central loan application page.
- Contact page.
- Branch enquiry.
- USSD, if integrated in the future.
- Manually registered walk-in customers by authorised staff.

### **10.2 Application URL structure**

- `/apply/`
- `/apply/<product-slug>/`
- `/application/received/<reference>/`

### **10.3 Application form**

Use a multi-step form to avoid overwhelming customers.

**Step 1: Select product**

- Loan product.
- Requested loan amount.
- Preferred repayment period.
- Purpose of borrowing.

**Step 2: Personal details**

- First name.
- Middle name, optional.
- Last name.
- Mobile number.
- Email address.
- Nationality, if required.
- County.
- Town.
- Residential address.

**Step 3: Employment or business details**

Conditional fields depending on the selected product:

For employed customers:

- Employer.
- Employment type.
- Job title.
- Monthly income.
- Employment duration.

For business customers:

- Business name.
- Business type.
- Business location.
- Business operating duration.
- Estimated monthly revenue.

For asset-backed loans:

- Asset type.
- Asset description.
- Relevant ownership or security information.

**Step 4: Supporting documents**

Where appropriate and approved:

- National ID.
- Payslips.
- Bank statements.
- Business documents.
- Asset ownership documents.
- Other product-specific documents.

**Step 5: Consent and submission**

- Privacy notice acknowledgement.
- Consent to be contacted.
- Declaration of information accuracy.
- Submission confirmation.

Collect only information necessary for the actual application stage. Do not make highly sensitive financial documents mandatory on an initial marketing enquiry form.

### **10.4 Application reference numbers**

Every successful submission must receive a unique reference.

Example:

`KC-APP-2026-000001`

Reference numbers should be generated safely and remain unique even when multiple applications are submitted simultaneously.

### **10.5 Application statuses**

Use configurable workflow statuses:

| Status              | Description                           |
| ------------------- | ------------------------------------- |
| New                 | Newly submitted                       |
| Received            | Successfully registered               |
| Contact Pending     | Awaiting customer follow-up           |
| Contacted           | Customer contacted                    |
| Documents Requested | Additional documents needed           |
| Under Review        | Application being reviewed            |
| Assessment          | Financial assessment                  |
| Referred            | Escalated to another officer          |
| Approved            | Approved by authorised decision-maker |
| Declined            | Declined                              |
| Withdrawn           | Customer withdrew                     |
| Closed              | Process completed                     |

For the initial corporate website, these statuses are administrative lead/application tracking statuses. Full credit underwriting and loan approval must only be enabled as a separately authorised and developed lending workflow.

### **10.6 Application administration**

Staff must be able to:

- View all applications.
- Search by reference.
- Search by customer name.
- Search by phone number.
- Filter by product.
- Filter by branch.
- Filter by date.
- Filter by status.
- View application details.
- Assign applications to staff.
- Add internal notes.
- Record customer contact attempts.
- Request additional information.
- Update application status.
- Export authorised reports.
- View application history.

All status changes must be recorded in an application activity log.

### **10.7 Customer-facing confirmation**

After submission:

- Display a successful submission message.
- Display the reference number.
- Send a confirmation email where an email is provided.
- Send SMS confirmation when SMS integration is enabled.
- Inform the customer that submission does not constitute approval.

### **10.8 Duplicate application handling**

Implement duplicate detection using configurable matching criteria.

Possible matching fields:

- Mobile number.
- Email address.
- Product.
- Recent application period.

Do not silently reject a submission simply because a customer has previously applied. Allow authorised staff to review duplicate candidates and retain a clear record of each submission.

## **11. Customer and prospect management**

Create a central customer/prospect registry.

The same person may submit several enquiries or applications for different products.

Avoid creating a completely separate customer record every time the same person applies.

### **11.1 Customer model**

Suggested fields:

- Customer number.
- First name.
- Middle name.
- Last name.
- Phone number.
- Email.
- County.
- Town.
- Customer type.
- Created date.
- Updated date.
- Customer status.

Customer types:

- Individual.
- Employee.
- Business owner.
- Company.
- Institution.
- Organization.
- Property owner.
- Tenant.
- Vehicle owner.
- Farmer.

### **11.2 Customer management features**

- Customer registration.
- Customer profile.
- Contact information.
- Application history.
- Enquiry history.
- Communication history.
- Assigned staff.
- Branch relationship.
- Customer notes.
- Customer consent records.
- Customer data access restrictions.

Use a controlled customer matching service. Do not rely on names alone to merge records.

## **12. Branch management**

The branches application must manage all physical Kitale Capital offices.

### **12.1 Branch model**

Fields:

- Branch name.
- Branch code.
- Slug.
- County.
- Town.
- Physical address.
- Postal address.
- Telephone.
- Email.
- Latitude.
- Longitude.
- Operating hours.
- Branch manager.
- Featured image.
- Description.
- Active status.

### **12.2 Branch features**

Public:

- Branch directory.
- Search.
- County filtering.
- Town filtering.
- Map display.
- Directions.
- Contact details.
- Branch-specific enquiries.

Administrative:

- Create branches.
- Edit branches.
- Archive branches.
- Assign managers.
- Manage operating hours.
- Upload branch images.
- Update coordinates.
- Manage branch contact details.

### **12.3 Map integration**

Use Google Maps links or another approved mapping service.

Avoid making the map API a mandatory dependency for accessing branch information.

The directory must remain usable if an external map service is unavailable.

## **13. Contact and customer support**

Separate general enquiries from customer support cases.

### **13.1 Contact enquiries**

URL:

`/contact/`

Fields:

- Full name.
- Phone.
- Email.
- Enquiry category.
- Subject.
- Message.
- Preferred contact method.
- Privacy acknowledgement.

Categories:

- General enquiry.
- Loan enquiry.
- Existing customer.
- Branch enquiry.
- Partnership.
- Complaint.
- Other.

### **13.2 Support ticket system**

URL:

`/support/`

A more comprehensive support system should provide:

- Unique ticket reference.
- Customer details.
- Ticket category.
- Priority.
- Subject.
- Description.
- Assigned officer.
- Ticket status.
- Internal notes.
- Customer responses.
- Attachment support.
- Resolution information.
- Created and updated timestamps.

Suggested ticket statuses:

- Open.
- Assigned.
- In Progress.
- Awaiting Customer.
- Escalated.
- Resolved.
- Closed.

### **13.3 Support administration**

Staff should be able to:

- View all tickets.
- Assign tickets.
- Respond to customers.
- Add internal notes.
- Change priority.
- Escalate cases.
- Track resolution time.
- Close resolved tickets.
- Search and filter records.

Internal staff notes must never appear in customer-facing responses.

## **14. FAQ management**

The FAQ module should be completely database-driven.

### **FAQ model**

- Question.
- Answer.
- Category.
- Related product.
- Display order.
- Is featured.
- Is published.
- Created date.
- Updated date.

Features:

- CRUD.
- Categories.
- Search.
- Product-specific FAQs.
- Featured FAQs.
- Drag-and-drop ordering, if implemented.
- SEO-friendly rendering.

## **15. Blog and financial education management**

The blog should be managed from the dashboard.

### **Features**

- Article creation.
- Rich-text editor.
- Draft and published states.
- Featured image.
- Author.
- Categories.
- Tags.
- SEO title.
- SEO description.
- URL slug.
- Related articles.
- Publication date.
- Scheduled publishing, if background processing is available.

Do not introduce an unnecessarily complicated editorial system in the first phase. A robust Django CMS-style article manager is sufficient.

# **PART VI – ADMINISTRATIVE DASHBOARD**

## **16. Administration architecture**

Kitale Capital must have a dedicated, professionally designed administrative dashboard.

Suggested URL:

`/dashboard/`

Use a custom Django dashboard rather than exposing the standard Django administration interface to everyday staff.

Django Admin can remain available for superuser-level technical administration, but operational users should work through the custom dashboard.

### **16.1 Dashboard layout**

Desktop:

- Collapsible sidebar.
- Top navigation.
- Search.
- Notifications.
- User profile.
- Breadcrumbs.
- Main content.
- Dashboard cards.
- Tables and charts.

Mobile:

- Responsive navigation drawer.
- Compact header.
- Stacked dashboard cards.
- Horizontally scrollable tables where necessary.
- Mobile-friendly forms.

### **16.2 Dashboard overview**

Display:

| Metric               | Description                   |
| -------------------- | ----------------------------- |
| Total enquiries      | All captured enquiries        |
| New enquiries        | Newly submitted               |
| Applications         | All registered applications   |
| Pending follow-ups   | Awaiting staff action         |
| Contacted customers  | Follow-up completed           |
| Under review         | Applications being reviewed   |
| Active products      | Published financing products  |
| Active branches      | Operating branches            |
| Open support tickets | Unresolved customer requests  |
| Recent activity      | Latest administrative actions |

Charts:

- Applications by month.
- Applications by product.
- Enquiries by source.
- Applications by status.
- Branch performance.
- Support ticket trends.

All dashboard figures must be computed from actual database records. Do not use hardcoded demonstration numbers in production.

### **16.3 Sidebar navigation**

Recommended structure:

```
OVERVIEW
  Dashboard
  Analytics

CUSTOMERS
  Customers
  Enquiries
  Applications
  Follow-ups

PRODUCTS
  Loan Products
  Categories
  Calculator Settings

OPERATIONS
  Branches
  Support Tickets
  Contact Enquiries

CONTENT MANAGEMENT
  Pages
  Homepage Sections
  Banners
  FAQs
  Blog
  Testimonials
  Resources
  Navigation Menus

COMMUNICATIONS
  Notifications
  Email Templates
  SMS Templates
  Newsletter

REPORTS
  Application Reports
  Product Reports
  Branch Reports
  Customer Reports
  Support Reports

SYSTEM
  Staff Users
  Roles & Permissions
  Activity Logs
  Site Settings
  Integrations
  Security Settings
```

### **16.4 Administrative user roles**

Create role-based access control.

| Role                 | Access                                |
| -------------------- | ------------------------------------- |
| Super Administrator  | Full system access                    |
| System Administrator | Technical configuration               |
| Website Manager      | CMS and website content               |
| Marketing Manager    | Banners, blog, campaigns              |
| Product Manager      | Product information and configuration |
| Application Officer  | Application enquiries and follow-ups  |
| Branch Manager       | Branch-specific operational records   |
| Customer Support     | Customer support and enquiries        |
| Reports Officer      | Approved reporting access             |
| Content Editor       | Page and article content              |

A user may have more than one role.

### **16.5 Permissions**

Use Django Groups and Permissions as the foundation.

Add object-level or queryset-based restrictions where required.

Examples:

- A branch manager should only access records assigned to their branch.
- A customer support officer should not automatically access all financial application documents.
- A marketing editor should not modify financial product rates.
- A content editor should not create staff accounts.
- Only authorised administrators should publish material changes to financial products.

Every sensitive operation must check permissions on the server.

# **PART VII – CMS AND WEBSITE MANAGEMENT**

## **17. Content management system**

The CMS should enable non-technical administrators to manage the public website.

### **17.1 Page management**

Administrators should be able to:

- Create pages.
- Edit pages.
- Publish pages.
- Unpublish pages.
- Archive pages.
- Change page titles.
- Change URL slugs.
- Upload featured images.
- Manage page sections.
- Configure SEO.
- Preview unpublished pages.

### **17.2 Dynamic homepage management**

The homepage should not require source-code changes for routine content updates.

Create configurable sections such as:

- Hero banner.
- Featured products.
- Company introduction.
- Why choose us.
- How it works.
- Calculator promotion.
- Branch highlights.
- Testimonials.
- Latest articles.
- FAQ highlights.
- CTA banners.

Each section should have:

- Enabled/disabled status.
- Display order.
- Heading.
- Subheading.
- Content.
- Images.
- CTA text.
- CTA destination.

### **17.3 Banner management**

Allow administrators to:

- Upload desktop banners.
- Upload mobile banners.
- Configure heading and text.
- Configure CTA.
- Set start and end dates.
- Enable or disable banners.
- Change display order.

Use responsive image variants rather than loading unnecessarily large desktop banners on mobile.

### **17.4 Navigation management**

Allow authorised administrators to configure:

- Main navigation.
- Footer navigation.
- Product menus.
- Resource menus.
- External links.

Restrict dangerous URL schemes and validate internal and external destinations.

# **PART VIII – DATABASE DESIGN**

## **18. MySQL database architecture**

Use MySQL 8.0+ where available on the production hosting environment.

Confirm the actual cPanel-supported MySQL or MariaDB version before finalising the production configuration.

Use:

- `InnoDB` storage engine.
- `utf8mb4` character set.
- Appropriate indexes.
- Foreign key constraints.
- Decimal fields for monetary amounts.
- Explicit transaction boundaries.
- Database migrations through Django.

### **18.1 Principal database entities**

| Application   | Main models                                                         |
| ------------- | ------------------------------------------------------------------- |
| Core          | SiteSettings, NavigationMenu, NavigationItem                        |
| Pages         | Page, PageSection                                                   |
| Products      | Product, ProductCategory, ProductFee, ProductRequirement            |
| Calculators   | CalculatorConfiguration, CalculationRecord                          |
| Customers     | Customer, CustomerConsent, CustomerNote                             |
| Applications  | LoanApplication, ApplicationDocument, ApplicationActivity, FollowUp |
| Branches      | Branch, BranchOperatingHour                                         |
| Contact       | ContactEnquiry                                                      |
| Support       | SupportTicket, SupportMessage, TicketAttachment                     |
| FAQs          | FAQ, FAQCategory                                                    |
| Blog          | Article, ArticleCategory, Tag                                       |
| Testimonials  | Testimonial                                                         |
| Marketing     | Banner, Campaign, NewsletterSubscriber                              |
| Notifications | Notification, NotificationTemplate, NotificationLog                 |
| Accounts      | StaffProfile, StaffBranch                                           |
| Audit         | AuditLog                                                            |

### **18.2 Database relationships**

The general relationship structure should be:

\#chatgpt-mermaid-\_r_1ed\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_1ed\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_1ed\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_1ed\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_1ed\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_1ed\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_1ed\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_1ed\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_1ed\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_1ed\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_1ed\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_1ed\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_1ed\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_1ed\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_1ed\_ p{margin:0;}#chatgpt-mermaid-\_r_1ed\_ .entityBox{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_1ed\_ .relationshipLabelBox{fill:rgb(48, 48, 48);opacity:0.7;background-color:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_1ed\_ .relationshipLabelBox rect{opacity:0.5;}#chatgpt-mermaid-\_r_1ed\_ .labelBkg{background-color:rgba(48, 48, 48, 0.5);}#chatgpt-mermaid-\_r_1ed\_ .edgeLabel{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_1ed\_ .edgeLabel .label rect{fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_1ed\_ .edgeLabel .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_1ed\_ .edgeLabel .label{fill:rgb(31, 78, 148);font-size:14px;}#chatgpt-mermaid-\_r_1ed\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_1ed\_ .edge-pattern-dashed{stroke-dasharray:8,8;}#chatgpt-mermaid-\_r_1ed\_ .node rect,#chatgpt-mermaid-\_r_1ed\_ .node circle,#chatgpt-mermaid-\_r_1ed\_ .node ellipse,#chatgpt-mermaid-\_r_1ed\_ .node polygon{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_1ed\_ .relationshipLine{stroke:rgb(175, 175, 175);stroke-width:1px;fill:none;}#chatgpt-mermaid-\_r_1ed\_ .marker{fill:none!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_1ed\_ [data-look=neo].labelBkg{background-color:rgba(48, 48, 48, 0.5);}#chatgpt-mermaid-\_r_1ed\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_1ed\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_1ed\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_1ed\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_1ed\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_1ed\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_1ed\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_1ed\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_1ed\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_1ed\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_1ed\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_1ed\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_1ed\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_1ed\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_1ed\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_1ed\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_1ed\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_1ed\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}PRODUCT_CATEGORYPRODUCTLOAN_APPLICATIONCUSTOMERCONTACT_ENQUIRYSUPPORT_TICKETBRANCHSTAFF_PROFILEAPPLICATION_DOCUMENTAPPLICATION_ACTIVITYFOLLOW_UPSUPPORT_MESSAGEPRODUCT_FEEcontainsreceivessubmitscreatesraisesreceivesemployscontainsrecordsgenerateshandlescontainsdefines

### **18.3 Database design requirements**

- Use UUIDs or carefully generated public identifiers where appropriate.
- Use internal primary keys for database relationships.
- Add unique constraints to reference numbers.
- Add indexes for phone, email, status, branch and submission date.
- Use soft deletion or archival for operational records.
- Avoid deleting applications and customer records that must be retained for legal or audit reasons.
- Record timestamps using timezone-aware Django fields.
- Use `DecimalField` for financial amounts.
- Use explicit data retention policies.

### **18.4 Recommended customer application reference**

```
KC-APP-2026-000001KC-APP-2026-000002KC-APP-2026-000003
```

Generate references through a transaction-safe sequence mechanism rather than relying on an ordinary `count() + 1` query.

# **PART IX – SECURITY, PRIVACY AND COMPLIANCE**

## **19. Security architecture**

Because the platform will handle personal information, employment details, customer contacts and potentially financial documents, security must be designed into the system from the beginning.

### **19.1 Authentication**

Implement:

- Django authentication.
- Secure password hashing.
- Password reset.
- Strong password policies.
- Session management.
- Login throttling.
- Optional staff two-factor authentication.
- Account activation and deactivation.
- Session expiry.
- Logout from all sessions.

Use a custom user model from the beginning, even if the initial platform only has administrators.

### **19.2 Authorisation**

Implement:

- Role-based permissions.
- Branch-level data restrictions.
- Application ownership.
- Restricted document access.
- Administrative action permissions.
- Sensitive information masking.
- Audit trails.

Never rely solely on hiding buttons in the frontend. Every action must be authorised by Django.

### **19.3 Application security**

Implement the following:

| Security area    | Implementation                       |
| ---------------- | ------------------------------------ |
| CSRF             | Django CSRF middleware               |
| XSS              | Django template autoescaping         |
| SQL injection    | Django ORM and parameterised queries |
| Clickjacking     | X-Frame-Options                      |
| HTTPS            | SSL certificate                      |
| Session security | Secure and HttpOnly cookies          |
| Passwords        | Django password hashers              |
| Upload security  | File validation and private storage  |
| Login protection | Rate limiting and throttling         |
| API security     | Authentication and permission checks |
| Audit            | Administrative activity records      |

### **19.4 File upload security**

Customer documents require special treatment.

Implement:

- Allowed file extensions.
- MIME-type verification.
- Maximum upload sizes.
- Randomised storage filenames.
- File content validation.
- Malware scanning where infrastructure permits.
- Private document storage.
- Authorised download views.
- Document access logging.
- Retention and deletion policies.

Never expose application documents through predictable public media URLs.

### **19.5 Rate limiting and abuse prevention**

Protect:

- Application forms.
- Contact forms.
- Login endpoints.
- Password reset.
- Newsletter subscriptions.
- Calculator endpoints.
- Public search endpoints.

Use rate limiting, honeypot fields and CAPTCHA where justified.

Avoid placing a CAPTCHA on every normal website interaction.

## **20. Kenyan legal and regulatory considerations**

Kitale Capital must be designed with Kenya's financial-services and data protection environment in mind.

Before launching, establish the actual legal entity, the financing activities it will undertake, the products it will offer and the applicable licensing arrangements.

Important considerations include:

1. Data Protection Act, 2019.
2. Applicable regulations issued under the Data Protection Act.
3. Registration and obligations of data controllers and processors, where applicable.
4. Central Bank of Kenya requirements where the business falls within its regulatory jurisdiction.
5. Digital Credit Providers Regulations, where applicable.
6. Consumer protection obligations.
7. Applicable disclosure of interest, fees and charges.
8. Credit Reference Bureau requirements where applicable.
9. Anti-money laundering and customer due diligence obligations where applicable.
10. Electronic communications and consent requirements.

Official resources:

- [Office of the Data Protection Commissioner](https://www.odpc.go.ke/?utm_source=chatgpt.com)
- [Central Bank of Kenya](https://www.centralbank.go.ke/?utm_source=chatgpt.com)
- [Kenya Law](https://new.kenyalaw.org/?utm_source=chatgpt.com)

**Critical implementation rule:** Do not assume that calling a product a loan, credit facility, salary advance or business financing changes its regulatory classification. The company must obtain appropriate legal and regulatory advice before offering regulated financial services.

The initial website can collect general enquiries and provide product information, but its application workflow must not imply that an unlicensed entity can approve or disburse regulated credit.

### **20.1 Privacy management**

Implement:

- Privacy policy.
- Consent records.
- Customer communication preferences.
- Data collection purpose.
- Data retention policies.
- Data access procedures.
- Data correction procedures.
- Data deletion or restriction workflows where legally applicable.
- Data breach incident logging.
- Staff access monitoring.

Consent should be purpose-specific. Consent to receive marketing communications must not automatically be bundled with the processing necessary to respond to a customer's application enquiry.

### **20.2 Audit logs**

Log important operations:

- Staff login.
- Failed login attempts.
- Customer record creation.
- Customer record updates.
- Application submission.
- Application assignment.
- Application status changes.
- Document access.
- Document deletion.
- Product configuration changes.
- Publication of financial product changes.
- Staff permission changes.
- System configuration changes.

Audit logs should capture:

- Actor.
- Action.
- Object type.
- Object identifier.
- Timestamp.
- IP address, where appropriate.
- Relevant before-and-after values, with sensitive information excluded or masked.

Audit records should be protected against ordinary staff modification.

# **PART X – NOTIFICATIONS AND INTEGRATIONS**

## **21. Email notifications**

Use Django's email framework.

Support SMTP configuration through environment variables.

Email events:

| Event                     | Recipient                 |
| ------------------------- | ------------------------- |
| Application submitted     | Customer                  |
| New application received  | Assigned team             |
| Application assigned      | Staff member              |
| Follow-up requested       | Customer, if appropriate  |
| Contact enquiry submitted | Customer and support team |
| Support ticket created    | Customer and support team |
| Support response          | Customer                  |
| Password reset            | Staff user                |

Create reusable HTML and plain-text email templates.

Store notification delivery records.

Do not expose internal application notes or confidential customer data in ordinary notification emails.

## **22. SMS integration**

Design an SMS integration service that can support Kenyan providers.

Potential providers include:

- Africa's Talking.
- Safaricom messaging services.
- Other approved SMS aggregators.

SMS functionality:

- Application acknowledgement.
- Reference number delivery.
- Follow-up notifications.
- Support ticket notifications.
- Important service announcements.

Create a provider abstraction so that changing SMS providers does not require rewriting the application workflow.

Example:

```
class SMSProvider:    def send_message(self, phone_number, message):        raise NotImplementedError
```

Implement provider-specific classes separately.

## **23. WhatsApp integration**

Design the system to support the WhatsApp Business Platform through an approved integration.

Possible functionality:

- Application acknowledgements.
- Customer support conversations.
- Enquiry follow-ups.
- Branch contact information.
- Approved template notifications.

Requirements:

- Verified business account.
- Approved phone number.
- Configured webhook.
- Secure webhook verification.
- Signature verification for incoming events.
- Message template approval.
- Customer consent and opt-in management.
- Message delivery logging.

Do not make WhatsApp essential to submitting an application.

## **24. Payment integration – future-ready**

The initial corporate website does not necessarily require an online loan repayment system.

However, the architecture should allow future integration with:

- M-Pesa Daraja.
- Paybill.
- STK Push.
- Bank transfers.
- Payment reconciliation.

Any future payment implementation must include:

- Transaction reference.
- Payment amount.
- Customer reference.
- Transaction status.
- Provider transaction ID.
- Callback verification.
- Idempotency protection.
- Reconciliation records.
- Failed transaction handling.

Never mark a payment as successful merely because the customer reaches a success URL. Confirm it using a trusted provider callback or reconciliation process.

# **PART XI – SEO, PERFORMANCE AND ACCESSIBILITY**

## **25. Search engine optimisation**

Every public page must support SEO configuration.

Implement:

- Custom SEO title.
- Meta description.
- Canonical URL.
- Open Graph metadata.
- Twitter/social preview metadata.
- Structured data.
- XML sitemap.
- Robots.txt.
- Breadcrumbs.
- SEO-friendly slugs.
- Image alt attributes.
- Internal linking.
- Redirect management.

### **25.1 Structured data**

Where accurate and applicable, support:

- Organization.
- FinancialService.
- LocalBusiness.
- BreadcrumbList.
- Article.
- FAQPage, subject to search-engine eligibility and applicable guidelines.

Do not fabricate reviews, ratings, addresses or regulatory credentials.

### **25.2 Sitemap generation**

Generate the XML sitemap dynamically from published records.

Include:

- Homepage.
- Published pages.
- Active loan products.
- Published blog articles.
- Active branch pages.
- Published resources.

Exclude:

- Dashboard.
- Login.
- Internal application pages.
- Customer-specific URLs.
- Private documents.
- Draft content.

Recommended endpoint:

`/sitemap.xml`

### **25.3 Performance**

Target:

- Fast initial page rendering.
- Minimal JavaScript.
- Optimised images.
- Lazy loading.
- CSS minification.
- Browser caching.
- Database indexing.
- Query optimisation.
- Pagination.
- Efficient HTMX responses.

Suggested Core Web Vitals targets:

| Metric | Target                   |
| ------ | ------------------------ |
| LCP    | 2.5 seconds or less      |
| INP    | 200 milliseconds or less |
| CLS    | 0.1 or less              |

These are performance goals, not guarantees.

### **25.4 Accessibility**

Follow WCAG 2.2 AA as the accessibility target.

Implement:

- Keyboard navigation.
- Visible focus states.
- Semantic HTML.
- Accessible labels.
- Accessible validation messages.
- Sufficient colour contrast.
- Descriptive links.
- Proper heading hierarchy.
- Screen-reader-friendly forms.
- Reduced-motion support.

# **PART XII – LOCAL DEVELOPMENT ENVIRONMENT**

## **26. Development setup on Ubuntu/Linux**

Develop locally using a Python virtual environment.

Recommended local dependencies:

- Python 3.12 or another version supported by the selected Django release and cPanel environment.
- MySQL 8.0+ or a compatible local MariaDB version.
- Node.js LTS.
- npm.
- Git.
- Tailwind CSS.
- Django.
- HTMX.
- Alpine.js.

Choose the Django version only after confirming Python compatibility with the production host. Prefer a supported Django LTS release where practical.

### **26.1 Create the project directory**

```
mkdir -p ~/Website\ Projects/Kitale\ Capital

cd ~/Website\ Projects/Kitale\ Capital

mkdir kitale-capital

cd kitale-capital
```

### **26.2 Create virtual environment**

```
python3 -m venv venv

source venv/bin/activate

python -m pip install --upgrade pip
```

### **26.3 Install Django dependencies**

Start with:

```
pip install Django
pip install mysqlclient
pip install Pillow
pip install python-dotenv
pip install whitenoise
pip install django-htmx
pip install django-filter
pip install django-widget-tweaks
pip install django-tinymce
pip install gunicorn
```

Additional packages can be introduced when justified:

- `django-environ` for environment configuration.
- `django-axes` for login protection.
- `django-ratelimit` for endpoint rate limiting.
- `django-storages` for external private file storage.
- `sentry-sdk` for error monitoring.

Do not install packages simply because they appear on a recommended list. Evaluate maintenance, security, compatibility and necessity.

### **26.4 Initialise Django**

```
django-admin startproject config .

mkdir apps

python manage.py startapp core apps/core
```

Create the remaining Django applications under `apps/`.

Configure Python packages properly and register application configurations.

### **26.5 Install frontend dependencies**

```
npm init -y

npm install -D tailwindcss @tailwindcss/cli daisyui

npm install htmx.org alpinejs
```

Use the Tailwind version and DaisyUI version that are mutually compatible.

For a Tailwind CSS v4 setup, configure the CSS entry file:

```
@import "tailwindcss";

@plugin "daisyui";

@source "../../../templates/**/*.html";
@source "../../../apps/**/*.html";
```

Verify the paths relative to the actual CSS entry file.

Compile the CSS:

```
npx @tailwindcss/cli \
    -i ./static/src/css/input.css \
    -o ./static/dist/css/app.css \
    --watch
```

Production build:

```
npx @tailwindcss/cli \
    -i ./static/src/css/input.css \
    -o ./static/dist/css/app.min.css \
    --minify
```

### **26.6 Frontend JavaScript**

Create a central JavaScript entry point:

`static/src/js/main.js`

```
import htmx from "htmx.org";
import Alpine from "alpinejs";

window.htmx = htmx;
window.Alpine = Alpine;

Alpine.start();
```

Configure the production JavaScript build using an appropriate bundler such as esbuild, or another lightweight build process.

Include the generated JavaScript bundle in the main template.

### **26.7 Local database**

Create a dedicated MySQL database:

```
CREATE DATABASE kitale_capital
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

CREATE USER 'kitale_user'@'localhost'
IDENTIFIED BY 'CHANGE_THIS_PASSWORD';

GRANT ALL PRIVILEGES ON kitale_capital.*
TO 'kitale_user'@'localhost';

FLUSH PRIVILEGES;
```

Use a secure password in the actual environment.

### **26.8 Environment variables**

Create `.env.example`:

```
DJANGO_SETTINGS_MODULE=config.settings.development

SECRET_KEY=replace-with-a-development-secret
DEBUG=True

ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=kitale_capital
DB_USER=kitale_user
DB_PASSWORD=replace-this
DB_HOST=127.0.0.1
DB_PORT=3306

EMAIL_HOST=
EMAIL_PORT=587
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
EMAIL_USE_TLS=True

DEFAULT_FROM_EMAIL=
```

Keep actual secrets in `.env`, which must be excluded from Git.

### **26.9 Initial migrations**

```
python manage.py makemigrations

python manage.py migrate

python manage.py createsuperuser

python manage.py runserver
```

### **26.10 Recommended local development commands**

```
# Activate environment
source venv/bin/activate

# Start Django
python manage.py runserver

# Watch frontend CSS
npm run dev

# Run tests
python manage.py test

# Check Django configuration
python manage.py check

# Generate migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic
```

Create convenient npm scripts for frontend development and production builds.

# **PART XIII – CPANEL PRODUCTION DEPLOYMENT**

## **27. Production deployment architecture**

The production environment must be designed specifically for cPanel shared hosting.

The target architecture is:

**Visitor / Browser**

HTTPS requests

**cPanel Apache Web Server**

Domain routing and static file delivery

**Phusion Passenger**

Python application execution / WSGI

**Django Application**

Views · Models · Forms · HTMX · Services

**MySQL**

Database records

**Private storage**

Customer documents

**Static Assets and Integrations**

CSS · JS · Images · SMTP · SMS · External APIs

### **27.1 Production hosting requirements**

Before deployment, verify:

- cPanel Python application support.
- Passenger availability.
- Supported Python version.
- MySQL version.
- SSH access.
- Python package installation permissions.
- Application restart capability.
- Static file serving configuration.
- Available disk space.
- Available memory.
- Execution time limits.
- Upload limits.
- Cron job availability.
- Backup facilities.

Do not assume every cPanel hosting package supports the same Python features.

### **27.2 Suggested deployment directory**

Keep application code outside the publicly accessible document root where possible.

Example:

```
/home/USERNAME/
│
├── kitale_capital/
│   ├── manage.py
│   ├── config/
│   ├── apps/
│   ├── templates/
│   ├── static/
│   ├── requirements.txt
│   └── passenger_wsgi.py
│
├── virtualenv/
│   └── ...
│
├── private/
│   ├── .env.production
│   ├── logs/
│   └── customer_documents/
│
└── public_html/
    └── static/
```

The actual paths must match the hosting provider's configuration.

### **27.3 cPanel Python application configuration**

In cPanel:

1. Open Setup Python App.
2. Create a Python application.
3. Select the compatible Python version.
4. Set the application root.
5. Set the application URL.
6. Configure the virtual environment.
7. Install dependencies.
8. Configure environment variables.
9. Configure the WSGI entry point.
10. Restart the application.

Example:

```
Application root: kitale_capital

Application URL: /

Application startup file: passenger_wsgi.py

Application entry point: application
```

The domain must be pointed to the appropriate application URL.

### **27.4 Passenger WSGI entry point**

Create:

`passenger_wsgi.py`

```
import osimport sysBASE_DIR = "/home/USERNAME/kitale_capital"if BASE_DIR not in sys.path:    sys.path.insert(0, BASE_DIR)os.environ.setdefault(    "DJANGO_SETTINGS_MODULE",    "config.settings.production")from django.core.wsgi import get_wsgi_applicationapplication = get_wsgi_application()
```

Replace `USERNAME` and paths with the actual cPanel account details.

Do not hardcode secrets inside this file.

### **27.5 Production database**

Create the database through cPanel's MySQL Database Wizard.

Example:

```
Database: USERNAME_kitale_capital

Database user: USERNAME_kitale_user

Database host: localhost
```

Important:

- cPanel typically prefixes database names and usernames.
- The database user must be assigned to the database.
- Grant only the privileges needed.
- Confirm the database host from the hosting provider.
- Use the production credentials in the environment configuration.

### **27.6 Production environment file**

Create `.env.production` outside the public document root.

Example:

```
DJANGO_SETTINGS_MODULE=config.settings.production

DEBUG=False

SECRET_KEY=YOUR_SECURE_PRODUCTION_SECRET

ALLOWED_HOSTS=kitale-capital.co.ke,www.kitale-capital.co.ke

DB_NAME=USERNAME_kitale_capital
DB_USER=USERNAME_kitale_user
DB_PASSWORD=YOUR_DATABASE_PASSWORD
DB_HOST=localhost
DB_PORT=3306

EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_HOST_USER=notifications@example.com
EMAIL_HOST_PASSWORD=YOUR_EMAIL_PASSWORD
EMAIL_USE_TLS=True

DEFAULT_FROM_EMAIL=notifications@example.com
```

Use the actual production domain once it has been acquired.

Restrict file permissions so other hosting users cannot read the environment file.

### **27.7 Production static files**

Configure:

```
STATIC_URL = "/static/"STATIC_ROOT = BASE_DIR / "staticfiles"MEDIA_URL = "/media/"MEDIA_ROOT = BASE_DIR / "media"
```

Use a production static file configuration that serves collected assets from the intended public static directory.

Run:

```
python manage.py collectstatic --noinput
```

Ensure that Tailwind's production CSS and JavaScript bundles are included in collected static assets.

### **27.8 Production security configuration**

At minimum:

```
DEBUG = FalseSESSION_COOKIE_SECURE = TrueCSRF_COOKIE_SECURE = TrueSECURE_SSL_REDIRECT = TrueSECURE_CONTENT_TYPE_NOSNIFF = TrueX_FRAME_OPTIONS = "DENY"SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
```

Only enable HTTPS redirection once the SSL certificate and reverse-proxy configuration are correctly established.

Configure trusted proxy headers only where the hosting provider's infrastructure requires them.

### **27.9 Deployment commands**

A typical deployment procedure:

```
# Enter project directory
cd ~/kitale_capital

# Activate cPanel virtual environment
source ~/virtualenv/kitale_capital/3.x/bin/activate

# Install requirements
pip install -r requirements.txt

# Check configuration
python manage.py check --deploy

# Apply database migrations
python manage.py migrate --noinput

# Collect static assets
python manage.py collectstatic --noinput

# Restart Passenger
mkdir -p tmp
touch tmp/restart.txt
```

The virtual environment path and Python version must be taken from cPanel's Setup Python App screen.

Do not run production migrations blindly. Back up the database first, especially when changing existing tables or introducing data migrations.

### **27.10 Deployment scripts**

Create a reusable deployment script.

`deploy_production.sh` should:

1. Enter the project directory.
2. Activate the correct virtual environment.
3. Verify required environment variables.
4. Install locked dependencies.
5. Run Django deployment checks.
6. Back up the database where supported.
7. Apply migrations.
8. Collect static files.
9. Restart Passenger.
10. Run a health check.
11. Record the deployment result.

The script must stop on failure rather than continuing with a partially deployed application.

Example:

```
#!/usr/bin/env bash

set -Eeuo pipefail

PROJECT_DIR="$HOME/kitale_capital"
VENV_DIR="$HOME/virtualenv/kitale_capital/3.x"

cd "$PROJECT_DIR"

source "$VENV_DIR/bin/activate"

echo "Checking production configuration..."

python manage.py check --deploy

echo "Applying migrations..."

python manage.py migrate --noinput

echo "Collecting static files..."

python manage.py collectstatic --noinput

echo "Restarting Passenger..."

mkdir -p tmp
touch tmp/restart.txt

echo "Deployment completed."
```

This is a starting deployment script. Database backup, environment loading, health checks and rollback handling must be implemented for the actual hosting environment.

### **27.11 Important cPanel hosting limitations**

cPanel shared hosting is suitable for the initial public website and moderate application traffic, provided its resources and configuration are adequate.

However, shared hosting may impose limitations on:

- Long-running background jobs.
- WebSockets.
- Persistent worker processes.
- High-volume SMS processing.
- Large file processing.
- CPU and memory.
- Database connections.
- Request execution time.

For the initial platform, use ordinary HTTP requests, HTMX and scheduled management commands.

Do not make Celery, Redis or WebSockets mandatory for the initial deployment.

If future business operations require high-volume processing or real-time communication, consider a VPS or managed application environment.

# **PART XIV – IMPLEMENTATION PHASES AND DEVELOPMENT ROADMAP**

## **28. Phased implementation strategy**

Develop Kitale Capital in clearly defined phases.

Each phase must produce a functional and testable deliverable before moving to the next.

The objective is to avoid building a large collection of disconnected modules that only become usable at the end.

**Development roadmap**

1. **Phase 1 – Foundation and infrastructure**

   Project setup, Django configuration, MySQL, Tailwind, DaisyUI, HTMX, Alpine.js and deployment foundations.
2. **Phase 2 – Design system and public website**

   Brand identity, navigation, homepage, responsive layouts and public corporate pages.
3. **Phase 3 – CMS and content management**

   Dynamic pages, homepage sections, banners, menus, FAQs, blog and SEO management.
4. **Phase 4 – Financial products and calculators**

   Product catalogue, product configuration, loan calculator engine and product landing pages.
5. **Phase 5 – Applications and CRM**

   Customer registry, enquiry capture, application workflows, reference numbers and follow-ups.
6. **Phase 6 – Branches and customer support**

   Branch management, contact enquiries, ticketing and customer support workflows.
7. **Phase 7 – Administration and analytics**

   Custom dashboard, staff accounts, permissions, reporting and audit trails.
8. **Phase 8 – Notifications and integrations**

   Email, SMS, WhatsApp integration foundations and external service connections.
9. **Phase 9 – Security, testing and optimisation**

   Security hardening, functional tests, performance, accessibility and SEO validation.
10. **Phase 10 – Production deployment**

    cPanel configuration, MySQL migration, SSL, backups, deployment scripts and production validation.

## **29. Detailed phase-by-phase implementation**

### **PHASE 1: Foundation and infrastructure**

**Objective:** Establish a stable development environment and the foundational application architecture.

Tasks:

1. Create the project repository.
2. Create Python virtual environment.
3. Install Django and dependencies.
4. Configure MySQL.
5. Create modular Django applications.
6. Configure environment-specific settings.
7. Configure custom user model.
8. Configure Django authentication.
9. Install Tailwind CSS.
10. Configure DaisyUI.
11. Install HTMX.
12. Install Alpine.js.
13. Configure frontend asset compilation.
14. Create global templates.
15. Configure static and media files.
16. Create initial migrations.
17. Create the initial superuser.
18. Implement error pages.
19. Configure logging.
20. Document local setup.

**Deliverables:**

- Working Django project.
- Functional local MySQL database.
- Configured frontend toolchain.
- Base template.
- Custom authentication foundation.
- Initial deployment-compatible project structure.

**Acceptance criteria:**

- Django starts successfully.
- Database migrations execute.
- Static assets compile.
- HTMX and Alpine.js work.
- Custom user model is active.
- No secrets are committed to Git.

### **PHASE 2: Design system and public website**

**Objective:** Build the complete responsive corporate website.

Tasks:

1. Finalise brand identity.
2. Establish design tokens.
3. Develop typography system.
4. Create reusable buttons.
5. Create reusable cards.
6. Create form components.
7. Create navigation.
8. Create mobile menu.
9. Create footer.
10. Build homepage.
11. Build About Us.
12. Build Contact Us.
13. Build How to Apply.
14. Build legal page layouts.
15. Build public content templates.
16. Optimise desktop and mobile layouts.

**Deliverables:**

- Complete public-facing website shell.
- Homepage.
- Corporate pages.
- Responsive navigation.
- Reusable component library.
- Mobile-friendly layouts.

**Acceptance criteria:**

- Navigation works on desktop and mobile.
- All public pages use consistent design components.
- Layout works on common mobile screen sizes.
- Forms are accessible.
- No broken internal links.

### **PHASE 3: CMS and content management**

**Objective:** Make the website content manageable through the administration dashboard.

Tasks:

1. Implement Page model.
2. Implement PageSection model.
3. Implement Banner model.
4. Implement NavigationMenu model.
5. Implement NavigationItem model.
6. Build page CRUD.
7. Build homepage section management.
8. Build banner management.
9. Build navigation management.
10. Implement image uploads.
11. Implement draft and publishing workflows.
12. Implement page previews.
13. Implement SEO metadata.
14. Implement CMS permissions.

**Deliverables:**

- Functional CMS.
- Dynamic homepage.
- Dynamic corporate pages.
- Banner management.
- Navigation management.
- SEO management.

**Acceptance criteria:**

- Administrators can create and update pages.
- Homepage content changes without code modifications.
- Draft pages are not publicly accessible.
- Published pages appear on the website.
- SEO metadata is editable.

### **PHASE 4: Loan products and calculator engine**

**Objective:** Implement a complete, configurable financing product catalogue.

Tasks:

1. Create product categories.
2. Create Product model.
3. Create ProductFee model.
4. Create ProductRequirement model.
5. Implement product CRUD.
6. Implement product publishing.
7. Build product catalogue.
8. Build product detail pages.
9. Implement product filtering.
10. Implement product search.
11. Build loan calculator service.
12. Implement flat-rate calculations.
13. Implement reducing-balance calculations.
14. Implement repayment schedule generation.
15. Implement calculator HTMX endpoint.
16. Implement product-specific calculator settings.
17. Implement financial disclaimers.
18. Implement product approval workflow.

**Deliverables:**

- Dynamic loan catalogue.
- Individual product landing pages.
- Configurable calculator.
- Repayment estimates.
- Administrative product manager.

**Acceptance criteria:**

- Administrators can create products without coding.
- Product pages render from database information.
- Calculations pass independently verified test cases.
- Invalid loan amounts are rejected.
- Product limits are enforced server-side.
- Financial rates and fees cannot be modified by unauthorised staff.

### **PHASE 5: Applications and CRM**

**Objective:** Implement customer lead capture and administrative application management.

Tasks:

1. Create Customer model.
2. Create LoanApplication model.
3. Create ApplicationActivity model.
4. Create ApplicationDocument model.
5. Create FollowUp model.
6. Create customer reference generator.
7. Implement multi-step application form.
8. Implement conditional form fields.
9. Implement validation.
10. Implement consent recording.
11. Implement document upload.
12. Implement duplicate candidate detection.
13. Implement application assignment.
14. Implement application status workflow.
15. Implement application search and filtering.
16. Implement internal notes.
17. Implement customer application history.
18. Implement application confirmation.

**Deliverables:**

- Functional application forms.
- Customer registry.
- Application management dashboard.
- Application reference system.
- Follow-up management.

**Acceptance criteria:**

- Successful submissions create database records.
- Every application receives a unique reference.
- Customers receive an acknowledgement where configured.
- Staff can manage application records.
- Application history is preserved.
- Private documents cannot be accessed without permission.

### **PHASE 6: Branches and customer support**

**Objective:** Provide physical branch discovery and organised customer support.

Tasks:

1. Implement Branch model.
2. Implement branch CRUD.
3. Implement branch directory.
4. Implement branch filters.
5. Implement branch detail pages.
6. Implement map directions.
7. Implement ContactEnquiry model.
8. Implement SupportTicket model.
9. Implement SupportMessage model.
10. Implement ticket references.
11. Implement ticket assignments.
12. Implement support status workflows.
13. Implement internal support notes.
14. Implement customer responses.
15. Implement support reporting.

**Deliverables:**

- Complete branch directory.
- Branch management dashboard.
- Contact enquiry system.
- Customer support ticket system.

**Acceptance criteria:**

- Branch information can be managed from the dashboard.
- Branch filters work correctly.
- Contact forms create enquiries.
- Tickets have unique references.
- Staff can assign and resolve tickets.
- Customer-facing messages are separated from internal notes.

### **PHASE 7: Administration and reporting**

**Objective:** Develop the complete operational dashboard.

Tasks:

1. Develop dashboard layout.
2. Develop sidebar navigation.
3. Develop dashboard overview.
4. Implement staff profile management.
5. Configure Django Groups.
6. Configure permissions.
7. Implement branch-level restrictions.
8. Implement product management screens.
9. Implement CMS screens.
10. Implement application management screens.
11. Implement customer management screens.
12. Implement support management screens.
13. Implement reports.
14. Implement charts.
15. Implement exports.
16. Implement activity logs.
17. Implement administrative notifications.

**Deliverables:**

- Complete custom dashboard.
- Role-based administration.
- Business overview.
- Reporting and analytics.
- Audit records.

**Acceptance criteria:**

- Staff can only access authorised modules.
- Dashboard figures reflect actual database records.
- Branch-level access is enforced.
- Administrative changes are auditable.
- Reports can be filtered and exported by authorised users.

### **PHASE 8: Notifications and integrations**

**Objective:** Connect Kitale Capital to external customer communication channels.

Tasks:

1. Configure SMTP.
2. Build email templates.
3. Implement email notification service.
4. Implement notification logging.
5. Integrate SMS provider.
6. Implement SMS templates.
7. Implement delivery status tracking.
8. Prepare WhatsApp Business integration.
9. Implement webhook endpoints where integration is authorised.
10. Implement provider configuration.
11. Implement retry and failure handling.
12. Implement customer communication preferences.

**Deliverables:**

- Email notification system.
- SMS notification system.
- WhatsApp integration foundation.
- Notification logs.
- Provider configuration interface.

**Acceptance criteria:**

- Application acknowledgements are delivered through enabled channels.
- Failed notifications are recorded.
- Retrying does not create duplicate application records.
- Customer communication preferences are respected.
- API credentials are protected.

### **PHASE 9: Security, testing and optimisation**

**Objective:** Ensure the platform is reliable, secure and ready for production.

Tasks:

1. Review authentication.
2. Review permissions.
3. Test CSRF protection.
4. Test file uploads.
5. Test private document access.
6. Test application validation.
7. Test calculator accuracy.
8. Test database constraints.
9. Test application workflows.
10. Test branch restrictions.
11. Test administrative access.
12. Test email and SMS.
13. Test mobile responsiveness.
14. Test accessibility.
15. Test SEO.
16. Optimise database queries.
17. Optimise images.
18. Configure production logging.
19. Run dependency security checks.
20. Conduct backup and restore testing.

**Deliverables:**

- Tested production candidate.
- Security review.
- Performance review.
- Test reports.
- Deployment checklist.

### **PHASE 10: Production deployment**

**Objective:** Deploy the application to the live Kitale Capital domain.

Tasks:

1. Verify cPanel hosting compatibility.
2. Configure domain and DNS.
3. Create production MySQL database.
4. Create production database user.
5. Create Python application.
6. Configure Passenger.
7. Install dependencies.
8. Configure production environment variables.
9. Configure SMTP.
10. Configure static files.
11. Configure private media storage.
12. Apply migrations.
13. Create initial administrator.
14. Enable SSL.
15. Configure secure cookies.
16. Run Django deployment checks.
17. Test public pages.
18. Test application forms.
19. Test calculators.
20. Test administrative dashboard.
21. Test notifications.
22. Configure database backups.
23. Configure file backups.
24. Configure application logs.
25. Configure uptime monitoring.
26. Perform final production verification.

**Deliverables:**

- Live Kitale Capital website.
- Operational administration dashboard.
- Production database.
- Working application and enquiry workflows.
- Documented deployment and recovery procedures.

# **PART XV – TESTING AND QUALITY ASSURANCE**

## **30. Testing strategy**

Testing must happen throughout development, not only at the end.

Use Django's built-in testing framework initially. Introduce additional tools only where necessary.

### **30.1 Unit testing**

Test:

- Product model validation.
- Application reference generation.
- Loan calculation formulas.
- Customer matching.
- Form validation.
- Permission checks.
- Notification services.
- Status transitions.

### **30.2 Integration testing**

Test:

- Application submission to database.
- Product selection to calculator.
- Customer creation and application linking.
- Application assignment.
- Status changes and audit logs.
- Support ticket creation.
- Email delivery integration.
- SMS provider integration.

### **30.3 Interface testing**

Test:

- Navigation.
- Mobile menu.
- HTMX requests.
- HTMX validation errors.
- Modal interactions.
- Calculator interactions.
- Search and filters.
- Pagination.
- Form error messages.

### **30.4 Security testing**

Test:

- Unauthorised dashboard access.
- Privilege escalation.
- Cross-branch access.
- CSRF attacks.
- XSS.
- Malicious uploads.
- Insecure direct object references.
- Session handling.
- Login brute-force attempts.
- Public exposure of private documents.

### **30.5 Browser testing**

Test the platform on:

- Chrome.
- Firefox.
- Microsoft Edge.
- Safari.
- Android browsers.
- Mobile Chrome.

### **30.6 Performance testing**

Check:

- Homepage loading.
- Product catalogue loading.
- Calculator response time.
- Application submission time.
- Dashboard queries.
- Large record pagination.
- Image loading.
- Static asset caching.

### **30.7 Backup and recovery testing**

Test:

- Database backup.
- Database restoration.
- Media backup.
- Application code recovery.
- Environment configuration recovery.
- Production deployment rollback.

A backup that has never been restored is not a verified recovery process.

# **PART XVI – INITIAL CONTENT AND CONFIGURATION**

## **31. Initial system configuration**

Before the website goes live, the administrator should be able to configure the following information.

| Configuration       | Description                    |
| ------------------- | ------------------------------ |
| Company name        | Kitale Capital                 |
| Company logo        | Main brand logo                |
| Favicon             | Website icon                   |
| Tagline             | Corporate slogan               |
| Company description | About information              |
| Physical address    | Registered/operational address |
| Telephone           | Customer support contacts      |
| Email               | Official email addresses       |
| Social media        | Official social links          |
| Currency            | KES                            |
| Country             | Kenya                          |
| Timezone            | Africa/Nairobi                 |
| Default language    | English                        |
| Working hours       | Customer support hours         |
| SMTP                | Email delivery                 |
| SMS provider        | SMS configuration              |
| SEO defaults        | Default metadata               |
| Privacy policy      | Approved privacy document      |
| Terms               | Approved terms                 |
| Footer              | Corporate footer information   |

Do not hardcode company contacts or branch information into templates.

## **32. Initial product catalogue**

The following is a proposed starting catalogue inspired by the financial products analysed earlier. It is not a statement that Kitale Capital currently offers these products.

| Product                     | Category               | Intended customers       |
| --------------------------- | ---------------------- | ------------------------ |
| Check Off Loans             | Salary-based financing | Salaried employees       |
| Civil Servant Loans         | Personal financing     | Eligible public servants |
| Logbook Loans               | Asset-backed financing | Vehicle owners           |
| Personal Loans              | Personal financing     | Eligible individuals     |
| SME Loans                   | Business financing     | Small businesses         |
| Business Loans              | Business financing     | Entrepreneurs            |
| Landlord Loans              | Property financing     | Property owners          |
| Import Duty Financing       | Import financing       | Vehicle importers        |
| Direct Import Financing     | Import financing       | Importers                |
| Dairy Financing             | Agricultural financing | Dairy farmers            |
| Insurance Premium Financing | Insurance financing    | Insurance customers      |
| Working Capital Loans       | Business financing     | SMEs                     |
| Stock Financing             | Business financing     | Retailers and traders    |

The administrator must be able to introduce new products without requiring developer intervention.

## **33. Initial website content requirements**

Before production, prepare:

- Company logo.
- Favicon.
- Company profile.
- Mission and vision.
- Corporate values.
- Product descriptions.
- Product eligibility requirements.
- Loan amounts.
- Repayment terms.
- Approved interest and fee disclosures.
- Required documents.
- Branch details.
- Official contacts.
- Approved corporate photographs.
- Product imagery.
- Privacy policy.
- Terms and conditions.
- Customer support procedures.
- Approved testimonials, if available.

All loan-related commercial information must be confirmed by the business before publication.

# **PART XVII – FUTURE EXPANSION**

## **34. Future-ready architecture**

Although the initial project is a corporate website and lead-generation platform, the system should be architected to accommodate additional modules.

These should not unnecessarily delay the initial launch.

### **Phase 2 of the business platform – Digital customer services**

Potential additions:

- Customer registration and login.
- Customer dashboard.
- Application tracking.
- Document submission.
- Customer profile management.
- Loan statement access.
- Repayment schedule viewing.
- Customer support conversations.
- Communication preferences.

### **Phase 3 – Full Loan Management System**

Potential additions:

- Credit scoring.
- KYC verification.
- Credit assessment.
- Underwriting.
- Approval workflows.
- Loan agreements.
- Disbursement.
- Repayment schedules.
- Loan balances.
- Collections.
- Arrears management.
- Loan restructuring.
- Settlement calculations.
- Credit Reference Bureau integrations.
- Financial accounting integrations.

### **Phase 4 – Digital financial services ecosystem**

Potential additions:

- M-Pesa integration.
- Automated reconciliation.
- USSD services.
- WhatsApp customer services.
- Mobile application.
- Agent and branch operations.
- Business intelligence.
- Advanced analytics.
- Fraud monitoring.
- Automated customer communication.

**Architecture requirement:** These future modules should integrate with the existing customer, product, branch and application records instead of introducing disconnected databases.

# **PART XVIII – DEVELOPMENT STANDARDS AND PROJECT GOVERNANCE**

## **35. Coding standards**

Follow these standards throughout development.

### **Django**

- Use class-based views where they improve maintainability.
- Use function-based views where they are simpler.
- Keep business logic out of templates.
- Keep complex business operations in service modules.
- Use Django Forms and ModelForms.
- Use model constraints.
- Use database transactions for critical operations.
- Use `select_related()` and `prefetch_related()` appropriately.
- Keep views focused.
- Separate public and administrative URLs.
- Write automated tests.
- Use migrations consistently.

### **Templates**

Create reusable components for:

- Header.
- Footer.
- Navigation.
- Buttons.
- Cards.
- Breadcrumbs.
- Alerts.
- Modals.
- Forms.
- Tables.
- Pagination.
- Empty states.
- Loading indicators.

Example:

```
templates/
├── components/
│   ├── header.html
│   ├── footer.html
│   ├── buttons/
│   ├── cards/
│   ├── forms/
│   ├── modals/
│   ├── navigation/
│   └── tables/
│
└── partials/
    ├── application/
    ├── calculator/
    ├── products/
    ├── branches/
    ├── support/
    └── dashboard/
```

### **HTMX**

- Return HTML partials for normal dynamic interactions.
- Validate requests on the backend.
- Include CSRF tokens.
- Use appropriate HTTP status codes.
- Avoid unnecessary full-page rendering.
- Use indicators for long-running requests.
- Prevent duplicate submissions.
- Handle network errors.
- Use confirmation prompts for destructive operations.

### **Alpine.js**

- Keep components small.
- Avoid duplicating server-side state.
- Use it for interface interactions.
- Avoid excessive global state.

### **Database**

- Use proper constraints.
- Avoid unnecessary duplicate records.
- Use database transactions.
- Add appropriate indexes.
- Preserve important business history.
- Never store passwords in plain text.
- Never use floating-point values for monetary calculations.

## **36. Git and version control**

Use Git throughout development.

Recommended branches:

```
main
develop
feature/public-website
feature/cms
feature/products
feature/calculators
feature/applications
feature/dashboard
feature/notifications
feature/deployment
```

Suggested commit conventions:

```
feat: add loan product management
feat: implement application workflow
feat: add loan calculator engine
feat: implement branch directory

fix: correct calculator rounding
fix: resolve application validation issue

refactor: separate application services
style: improve mobile navigation

docs: add deployment documentation
test: add product calculation tests
```

Never commit:

- `.env`
- `.env.production`
- Database backups.
- Customer documents.
- Production credentials.
- Private API keys.
- Secret configuration files.

# **PART XIX – FINAL PROJECT ACCEPTANCE CHECKLIST**

## **37. Production readiness checklist**

Use this checklist before declaring Kitale Capital complete.

**Project completion tracker**

# **0%**

0 of 58 acceptance criteria completed

**Foundation and architecture**

0/7

Django project is properly structured

MySQL connection works

Environment configurations are separated

Custom user model is implemented

Tailwind and DaisyUI compile correctly

HTMX and Alpine.js work

Git repository is configured

**Public website**

0/10

Homepage is complete

About Us is complete

Product catalogue is functional

Individual product pages work

Contact page works

Branch directory works

FAQs work

Blog and resources work

Legal pages are published

Mobile responsiveness is verified

**CMS**

0/6

Pages can be created and edited

Homepage sections are manageable

Banners can be managed

Navigation is configurable

SEO metadata is editable

Publishing permissions work

**Products and applications**

0/10

Product CRUD works

Product categories work

Calculator is accurate

Product-specific limits are enforced

Application forms work

Unique references are generated

Application statuses work

Customer records are managed

Application history is retained

Document access is protected

**Administration**

0/7

Custom dashboard is complete

Staff accounts work

Roles and permissions work

Branch restrictions work

Reports use real data

Audit logs work

Administrative search and filters work

**Communications and security**

0/7

Email notifications work

SMS integration is tested if enabled

Consent is recorded

Login protection is configured

Private uploads are secured

CSRF and session security are checked

Privacy and compliance review is complete

**Production deployment**

0/11

cPanel Python compatibility is verified

Passenger application works

Production MySQL works

SSL is active

DEBUG is disabled

Static files load correctly

Production environment secrets are secured

Database backup works

Restoration has been tested

Deployment script works

Production health checks pass

Reset checklist

# **38. Final implementation recommendation**

I recommend developing Kitale Capital as a **Django modular monolith with a custom CMS and administrative dashboard**, rather than treating it as a collection of static pages.

The most important architectural decisions are:

1. **Django is the source of truth.** All customer information, products, applications, permissions and business logic belong in Django.
2. **DaisyUI is the primary UI component library.** Tailwind provides the styling foundation, while HTMX and Alpine.js provide dynamic behaviour.
3. **MySQL is the production database.** Develop with a compatible database locally and validate the exact production version before deployment.
4. **The website is database-driven.** Administrators must manage products, pages, banners, branches and FAQs without editing templates.
5. **Applications are centrally managed.** Every enquiry must have a reference number, customer association, status and activity history.
6. **The dashboard is a first-class application.** It must provide actual business management functionality, not merely display statistics.
7. **Security and privacy are foundational.** Customer documents, application information and staff permissions must be protected.
8. **cPanel compatibility is a design constraint from day one.** Avoid dependencies on infrastructure that the intended shared hosting cannot support.
9. **Future loan management capabilities must be anticipated.** However, keep the initial public website and lead-management workflows separate from actual credit underwriting and disbursement.

**Recommended development order:** Build the foundation, complete the public website, implement the CMS, then develop products and calculators, followed by applications, CRM, branches, customer support and the administrative dashboard. Finish with integrations, security testing and cPanel deployment.

The resulting Kitale Capital platform should be a sophisticated corporate financial-services website with a proper operational backend, not simply a marketing website with a few enquiry forms.
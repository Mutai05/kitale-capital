# Kitale Capital — Updated Comprehensive Technical Specification

**Version:** 2.0  
**Date:** 17 December 2026  
**Stack:** Django · HTMX · Alpine.js · Tailwind CSS · DaisyUI · MySQL · cPanel  
**Scope:** Public Website · CMS Dashboard · Administration Dashboard

---

# PART I — PROJECT OVERVIEW

## 1. Introduction

Kitale Capital is a Kenyan financial-services brand and digital lending information platform built to connect individuals, salaried employees, entrepreneurs, businesses, property owners, and other eligible customers with accessible financing solutions.

The platform is the company's primary digital presence. It combines a professional corporate website with a full content management system, a complete internal business operations environment, loan product management, lead and application management, branch operations, customer support tooling, analytics, and administrative controls.

**The objective is not a brochure website.** The objective is a robust, extensible financial-services platform designed so that additional capabilities — customer accounts, digital loan processing, loan management, and payment integrations — can be introduced without rebuilding the platform.

## 2. Project Objectives

1. Establish a professional, credible online presence for Kitale Capital.
2. Communicate the company's identity, services, values, and financial products.
3. Present individual loan products through dedicated landing pages.
4. Provide interactive, backend-driven loan calculators.
5. Allow prospective customers to submit online loan enquiries and applications.
6. Capture, organise, and manage prospective customer information through a central CRM.
7. Provide branch discovery, contact information, and branch-specific enquiries.
8. Offer comprehensive FAQs, financial education, and CSR content.
9. Provide accessible customer support and enquiry channels.
10. Allow authorised administrators to manage all website content without editing source code.
11. Support search engine optimisation and digital marketing.
12. Provide secure administration, role-based permissions, and complete audit trails.
13. Support future integrations with SMS, email, WhatsApp, and payment services.
14. Provide a reliable local-to-production deployment workflow.
15. Maintain a scalable architecture ready for a full lending management system.

## 3. Core Development Principles

- **Django-first:** Business logic, permissions, validation, and data management reside in Django — not JavaScript.
- **Server-rendered:** Django Templates rather than a frontend framework.
- **Progressive enhancement:** The website remains usable without full JavaScript dependency.
- **HTMX interactions:** Dynamic server-rendered components and asynchronous form submissions.
- **Alpine.js for lightweight UI:** Menus, drawers, accordions, modals, toggles, and tabs.
- **Reusable design system:** Shared component library across all three environments.
- **Database-driven content:** Products, branches, FAQs, banners, testimonials, and corporate information are all manageable from the dashboards.
- **Mobile-first:** Every page and component designed for smartphones before scaling up.
- **Security-first:** Personal information and financial enquiry data are protected by design.
- **Deployment-aware:** Built locally with the cPanel production environment in mind from the start.
- **Extensibility:** Architecture ready for additional financial and operational modules without rebuilding.

---

# PART II — SYSTEM ARCHITECTURE

## 4. Three-Environment Architecture

Kitale Capital operates as three distinct user-facing environments sharing one Django backend and one MySQL database.

```
┌─────────────────────────────────────────────────────────────┐
│                    PUBLIC WEBSITE  /                        │
│  Homepage · Products · Calculator · Applications · Branches │
│  Contact · Resources · FAQs · Support · Legal Pages         │
└─────────────────────────────────────────────────────────────┘
                            │
┌─────────────────────────────────────────────────────────────┐
│               CMS DASHBOARD  /cms/                          │
│  Pages · News · CSR · Media · SEO · Navigation · Config     │
└─────────────────────────────────────────────────────────────┘
                            │
┌─────────────────────────────────────────────────────────────┐
│          ADMINISTRATION DASHBOARD  /administration/         │
│  CRM · Applications · Products · Branches · Support         │
│  Reports · Staff · System Settings · Communications         │
└─────────────────────────────────────────────────────────────┘
                            │
┌─────────────────────────────────────────────────────────────┐
│              SHARED DJANGO BACKEND                          │
│  Auth · Permissions · MySQL · Notifications · Audit         │
│  File Storage · Business Logic · Integrations               │
└─────────────────────────────────────────────────────────────┘
                            │
┌─────────────────────────────────────────────────────────────┐
│          MySQL DATABASE + PRIVATE/PUBLIC STORAGE            │
└─────────────────────────────────────────────────────────────┘
```

**CMS and Administration are separate at the interface, permissions, URL, and session level.** They are not two menu sections inside the same dashboard. However, they share a single modular Django backend rather than two separate projects, which simplifies deployment, authentication, and data consistency.

### 4.1 Environment Separation Table

| Functionality | CMS | Administration |
|---|---|---|
| Create and edit website pages | ✓ | — |
| Publish news and announcements | ✓ | — |
| Manage CSR content | ✓ | — |
| Manage SEO and sitemap | ✓ | — |
| Manage media library | ✓ | — |
| Manage customer records | — | ✓ |
| Manage loan applications | — | ✓ |
| Manage financial products (operational) | — | ✓ |
| Manage branches and staff | — | ✓ |
| Manage support tickets | — | ✓ |
| Manage business reports | — | ✓ |
| Manage system-wide integrations | Limited CMS settings | ✓ |

**One important exception:** The CMS can manage how financial products are presented publicly (promotional descriptions, featured banners). It must not independently change financial product terms, rates, fees, or eligibility — those are owned by the Administration Dashboard.

### 4.2 URL Structure

| Environment | URL |
|---|---|
| Public website | `/` |
| CMS login | `/cms/login/` |
| CMS dashboard | `/cms/` |
| CMS pages | `/cms/pages/` |
| CMS news | `/cms/news/` |
| CMS CSR | `/cms/csr/` |
| CMS media | `/cms/media/` |
| CMS SEO | `/cms/seo/` |
| CMS settings | `/cms/settings/` |
| Administration login | `/administration/login/` |
| Administration dashboard | `/administration/` |
| CRM | `/administration/crm/` |
| Applications | `/administration/applications/` |
| Products | `/administration/products/` |
| Branches | `/administration/branches/` |
| Customer support | `/administration/support/` |
| Reports | `/administration/reports/` |
| System settings | `/administration/settings/` |

---

## 5. Technology Stack

| Layer | Technology | Responsibility |
|---|---|---|
| Backend | Python Django | Application logic, routing, authentication |
| Frontend | Django Templates | Server-rendered interfaces |
| Dynamic requests | HTMX | Partial rendering and asynchronous requests |
| Client interactions | Alpine.js | Lightweight UI states |
| CSS framework | Tailwind CSS | Layout, styling, responsive design |
| Component library | DaisyUI (primary) | Reusable styled components |
| Extended components | Flowbite (selective) | Complex widgets where DaisyUI is insufficient |
| Database | MySQL 8.0+ | Persistent application data |
| Image processing | Pillow | Image uploads and processing |
| Forms | Django Forms / ModelForms | Validation and data handling |
| Background processing | Management commands (initially) | Notifications and maintenance jobs |
| Email | SMTP | Application and customer notifications |
| Static files | Django staticfiles + WhiteNoise | CSS, JavaScript, and assets |
| Production server | cPanel Apache + Phusion Passenger | Django application execution |
| Version control | Git | Source code management |

**DaisyUI is the default component system.** Flowbite components may be introduced selectively for complex widgets (date pickers, tooltips) where DaisyUI does not provide a clear functional solution. Do not import overlapping components from both libraries.

### 5.1 Frontend Division of Responsibilities

| Technology | Usage |
|---|---|
| Tailwind CSS | Spacing, typography, layout, responsive styling |
| DaisyUI | Buttons, cards, badges, alerts, tabs, modals, forms, navigation |
| HTMX | Dynamic forms, filters, pagination, search, calculators, status updates |
| Alpine.js | Menus, drawers, accordions, mobile navigation, modals, toggles, tabs |
| Django Templates | Page structure, layouts, components, rendering |

Avoid React, Vue, Angular, or Next.js.

### 5.2 HTMX Usage Standards

HTMX must handle all interactions that benefit from server-rendered partial updates:

- Loan calculator submissions
- Product filtering and search
- Branch searching and filtering
- FAQ search
- Application form validation and submission
- Contact form submission
- Newsletter subscription
- Dynamic pagination in all listing views
- Administrative table filtering and sorting
- Dashboard statistics and counters
- Application and ticket status updates
- Inline record editing where appropriate

Django remains responsible for validation, data saving, permission checks, and responses. Never trust HTMX request values without server-side verification.

### 5.3 Alpine.js Usage Standards

Alpine.js handles local interface state only:

- Mobile navigation drawer
- Mega menus and dropdowns
- Modal visibility
- FAQ accordions
- Cookie consent banner
- Interactive tabs
- Sticky application CTA behaviour
- Theme controls
- Mobile application shortcuts
- Slide-over panel visibility

Do not use Alpine.js to replicate Django business logic or to calculate financial values.

---

## 6. Project Directory Structure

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
│   └── settings/
│       ├── __init__.py
│       ├── base.py
│       ├── development.py
│       ├── production.py
│       └── testing.py
│
├── apps/
│   │
│   ├── accounts/          # Custom user model, authentication
│   ├── permissions/       # Role groups, permission helpers
│   │
│   ├── core/              # Shared utilities, site settings, homepage
│   ├── pages/             # CMS-managed corporate pages
│   ├── products/          # Loan product catalogue
│   ├── calculators/       # Loan calculation engine
│   ├── applications/      # Loan enquiry and application management
│   ├── customers/         # Customer/prospect registry
│   ├── crm/               # CRM interactions and relationship management
│   ├── branches/          # Branch directory and management
│   ├── contact/           # General contact enquiries
│   ├── support/           # Customer support tickets and complaints
│   ├── faqs/              # FAQ management
│   ├── blog/              # Articles and financial education
│   ├── testimonials/      # Customer testimonials
│   ├── marketing/         # Banners, campaigns, newsletter
│   ├── notifications/     # Email and SMS notifications
│   ├── communications/    # Communication centre
│   ├── tasks/             # Tasks and follow-up management
│   ├── staff/             # Staff and HR records
│   ├── documents/         # Secure document storage
│   ├── reports/           # Reporting and analytics
│   ├── audit/             # Activity logs and security auditing
│   ├── integrations/      # External service integrations
│   ├── workflows/         # Configurable workflow management
│   │
│   ├── cms/               # CMS dashboard views and logic
│   ├── cms_users/         # CMS-specific user management
│   ├── media_library/     # Managed media library
│   ├── seo/               # SEO metadata management
│   └── publishing/        # Content publishing workflow
│
├── templates/
│   ├── base.html
│   ├── public/
│   │   ├── base.html
│   │   ├── home/
│   │   ├── products/
│   │   ├── branches/
│   │   ├── calculators/
│   │   ├── applications/
│   │   ├── blog/
│   │   ├── contact/
│   │   ├── support/
│   │   ├── faqs/
│   │   └── pages/
│   ├── components/
│   ├── partials/
│   ├── emails/
│   │
│   ├── cms/
│   │   ├── base.html
│   │   ├── dashboard/
│   │   ├── pages/
│   │   ├── news/
│   │   ├── csr/
│   │   ├── media/
│   │   ├── seo/
│   │   └── components/
│   │
│   └── administration/
│       ├── base.html
│       ├── dashboard/
│       ├── crm/
│       ├── applications/
│       ├── products/
│       ├── branches/
│       ├── support/
│       ├── reports/
│       ├── settings/
│       └── components/
│
├── static/
│   ├── src/
│   │   ├── css/input.css
│   │   └── js/main.js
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
│   └── testimonials/
│
├── private_storage/       # Customer documents — never publicly served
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

### 6.1 Settings Architecture

**`base.py`:** Installed applications, middleware, templates, database interface, authentication, static files, media configuration, internationalisation, security defaults.

**`development.py`:** Local MySQL, debug mode, local hosts, console email backend, development logging.

**`production.py`:** Debug disabled, allowed hosts, HTTPS settings, secure cookies, production MySQL credentials, SMTP configuration, production static and media paths, error logging, secure secret management.

**`testing.py`:** Test database configuration, test-specific overrides.

Never hardcode production credentials, API keys, or passwords. Use environment variables.

---

# PART III — PUBLIC WEBSITE

## 7. Brand and Visual Direction

### 7.1 Brand Identity

**Brand:** KITALE CAPITAL  
**Positioning:** *Your Financial Growth Partner.*

Alternative messaging:
- Financing Opportunities. Real Possibilities.
- Empowering Your Financial Journey.
- Finance That Moves You Forward.
- Building Possibilities Through Accessible Finance.

The brand must have an original identity. Do not use Platinum Credit's branding, text, photography, or visual assets.

### 7.2 Colour Palette (Proposed)

| Colour | Hex | Usage |
|---|---|---|
| Deep Navy | `#14243A` | Primary brand, sidebar |
| Royal Blue | `#1D4ED8` | Primary actions, links |
| Gold | `#C5A46D` | Premium accents |
| Off White | `#F5F7FA` | Main background |
| Charcoal | `#202B38` | Body text |
| White | `#FFFFFF` | Cards and surfaces |
| Green | `#15803D` | Success states |
| Red | `#DC2626` | Error states |

These are proposed starting colours, not fixed brand specifications. Centralise them in the Tailwind theme configuration so they can be changed globally.

### 7.3 Layout Standards

**Desktop:**
- Maximum content width: 1,440px
- Main content width: 1,280–1,360px
- Consistent 12-column grid
- Generous but controlled whitespace
- Sticky navigation where appropriate

**Mobile:**
- Responsive single-column layouts
- Compact header
- Accessible mobile navigation drawer
- Large touch targets (minimum 44×44 CSS pixels)
- Optimised images
- Sticky application CTA where appropriate
- Mobile-friendly forms and calculators

---

## 8. Public Website Page Inventory

All public pages must be database-driven where content is expected to change.

### 8.1 Homepage — `/`

**Sections (all independently manageable from the Administration Dashboard):**

| Section | Key content |
|---|---|
| A. Top bar | Support telephone, email, working hours, social media |
| B. Main navigation | Logo, Home, About Us, Loan Products (mega menu), Calculators, Branches, Resources, Contact Us, Apply Now |
| C. Hero | Headline, description, Apply Now CTA, Explore Products CTA, imagery, optional promo message |
| D. Product discovery | Featured loan product cards with image, name, description, target customer, indicative amount, Learn More, Apply Now |
| E. Company introduction | Corporate overview, mission, values, Learn About Us CTA |
| F. Why choose us | Approved differentiators (accessible channels, support, transparency, flexibility, branch network) |
| G. How it works | Four-step visual process: Explore → Check eligibility → Submit enquiry → Receive follow-up |
| H. Loan calculator | Simplified embedded calculator |
| I. Branch discovery | Selected branches with View All CTA |
| J. Financial education | Recent articles |
| K. FAQs | Common questions with expandable answers |
| L. Final CTA | Prominent application invitation |
| M. Footer | Corporate info, product links, branches, support, legal, privacy, social media, copyright, regulatory info |

The Loan Products dropdown must dynamically display active product categories and featured products from the database.

### 8.2 About Us — `/about/`

- Company introduction and history
- Vision, mission, and core values
- Leadership and management (where approved for publication)
- Corporate approach and financial inclusion objectives
- Community engagement

### 8.3 Loan Products Catalogue — `/loans/`

Features:
- All active products
- Product categories with filter
- Search by product name
- Filter by customer type
- Featured products
- Product cards (image, name, description, target customer, indicative range, Learn More, Apply Now)

Only approved and published products appear publicly.

**Proposed product categories:**

| Category | Example products |
|---|---|
| Personal Financing | Personal Loans |
| Salary Financing | Check Off Loans |
| Asset Financing | Logbook Loans |
| Business Financing | SME Loans, Working Capital |
| Property Financing | Landlord Loans |
| Agricultural Financing | Dairy Financing |
| Import Financing | Import Duty Financing, Direct Import Financing |
| Insurance Financing | Insurance Premium Financing |

Categories are configurable from the Administration Dashboard.

### 8.4 Product Detail Pages — `/loans/<slug>/`

Every product has a consistent dedicated landing page with the following sections:

1. Product hero
2. Product description and purpose
3. Target customers
4. Loan amount range
5. Repayment duration and frequency
6. Interest and fees disclosure
7. Eligibility requirements
8. Required documentation
9. Product benefits
10. Application process (step-by-step)
11. Repayment information
12. Product-specific FAQs
13. Loan calculator
14. Related products
15. Apply Now CTA

All content is retrieved from the database. No product page content is hardcoded in templates.

### 8.5 How to Apply — `/how-to-apply/`

Explains: product identification → eligibility and requirements → document preparation → enquiry submission → application follow-up → assessment → approval communication → disbursement process.

Clearly distinguishes a submitted enquiry from an approved loan application.

### 8.6 Loan Calculator — `/loan-calculator/`

Central calculator for all supported products. Covered in detail in Part V.

### 8.7 Branches — `/branches/`

Features:
- Branch cards with name, town, county, address, telephone, email, operating hours, image, directions, Contact Branch CTA
- Search by name or town
- Filter by county
- Individual branch pages at `/branches/<slug>/`

**Branch detail page contains:** overview, address, telephone, email, operating hours, map link, directions, services available, branch-specific enquiry form.

### 8.8 Contact Us — `/contact/`

- Contact details (telephone, email, physical address, map)
- Categorised contact enquiry form
- Department selection
- Branch selection
- Social media links
- Customer support information

### 8.9 FAQs — `/faqs/`

- Searchable FAQs (HTMX-powered)
- Category filters
- Expandable answers
- Related product links

Suggested categories: General · Loan Applications · Eligibility · Interest and Fees · Repayment · Logbook Loans · Business Financing · Customer Support · Privacy and Security.

### 8.10 Corporate Responsibility — `/corporate-responsibility/`

Community initiatives, financial literacy, entrepreneurship support, environmental initiatives, CSR news and photo gallery.

### 8.11 Resources / Blog — `/resources/` and `/resources/<slug>/`

Categories: Financial literacy · Personal finance · Business growth · Entrepreneurship · Loan education · Agriculture · Asset financing · Company announcements.

Supports: rich text, featured images, author profiles, categories, tags, SEO metadata, related articles.

### 8.12 Customer Support — `/support/`

Online support ticket submission separate from general enquiries and loan applications.

### 8.13 Apply — `/apply/` and `/apply/<product-slug>/`

Multi-step application form. Covered in detail in Part VI.

### 8.14 Legal Pages

| Page | URL |
|---|---|
| Privacy Policy | `/privacy-policy/` |
| Terms and Conditions | `/terms-and-conditions/` |
| Cookie Policy | `/cookie-policy/` |
| Data Protection | `/data-protection/` |
| Complaints Procedure | `/complaints/` |
| Credit Disclosure | `/credit-disclosure/` |

All legal pages are CMS-managed. Content must be reviewed and approved by qualified legal counsel against actual company operations and regulatory obligations before publication.

---

# PART IV — DESIGN SYSTEM AND RESPONSIVENESS

## 9. App-First Responsive Design Philosophy

Kitale Capital should feel like a premium, professionally designed software product — not a website with dashboards squeezed onto smaller screens. The design adapts intelligently to the device rather than simply shrinking a desktop layout.

### 9.1 Responsive Breakpoints

| Device | Design behaviour |
|---|---|
| Large desktop (≥1280px) | Full sidebar, multi-column workspace, advanced data tables |
| Laptop (1024–1279px) | Compact sidebar, optimised grids and panels |
| Tablet landscape (768–1023px) | Collapsible sidebar, adaptable workspace |
| Tablet portrait (640–767px) | Drawer navigation, two-column cards where practical |
| Smartphone (≤639px) | App bar, bottom navigation, single-column compact screens |
| Small smartphone (≤374px) | Prioritised content, simplified controls, focused workflows |

Configure breakpoints consistently in Tailwind CSS.

### 9.2 Desktop Dashboard Layout

- Fixed or collapsible left sidebar with navigation
- Top bar with global search, notifications, and user profile
- Main workspace uses full available width
- Dashboard KPI cards in responsive grids
- Data tables with pagination, filters, and column controls
- Side drawers for quick record previews
- Modal windows for confirmations and focused operations
- Keyboard shortcuts where useful
- Multiple content panels without unnecessary full-page navigation

### 9.3 Mobile Dashboard Layout

- Compact top app bar (logo, notifications, user menu)
- Bottom navigation for primary sections
- Slide-out navigation drawer for secondary modules
- Floating action buttons for frequent actions
- Contextual action menus
- Full-screen workflows for complex tasks
- Multi-step wizards instead of long single-page forms
- Tab-based profiles instead of endless vertical scrolling

### 9.4 No-Long-Scroll Principle

| Traditional approach | Kitale Capital approach |
|---|---|
| Long dashboard page | Compact dashboard with prioritised widgets |
| Long customer list | Searchable, paginated list |
| Huge application form | Multi-step wizard with progress indicators |
| Long customer profile | Tabs and focused detail panels |
| Long settings page | Categorised settings screens |
| Huge support ticket page | Compact inbox and conversation view |
| Endless report page | Summary cards, filters, and drill-down views |

This is not about removing useful information. It is about presenting information progressively at the right moment.

### 9.5 Interaction Patterns

| Pattern | Usage |
|---|---|
| HTMX search and filtering | All listing views |
| Inline status changes | Application and ticket management (with permission checks) |
| Slide-over panels | Quick record previews without navigation |
| Modal forms | Simple create/edit operations |
| Dedicated pages | Complex workflows (application detail, customer profile) |
| Multi-step forms | Applications, registrations |
| Skeleton loading states | All HTMX-loaded content |
| Toast notifications | Success and error feedback |
| Confirmation dialogs | Destructive actions |

### 9.6 Mandatory Technical Responsiveness Requirements

1. Mobile-first implementation for every page and component.
2. No horizontal overflow at any supported screen width.
3. No unnecessarily tall dashboard pages.
4. Persistent and predictable mobile navigation at all times.
5. Touch targets a minimum of 44×44 CSS pixels.
6. Forms optimised for mobile keyboards and autofill.
7. Tables transform into compact cards or focused detail views on small screens.
8. Charts resize and retain readable labels on all screen sizes.
9. Modals become full-screen or bottom-sheet on small devices where appropriate.
10. Fast navigation with HTMX, caching, and optimised assets.
11. WCAG 2.2 AA accessibility target.
12. Test on real desktop, tablet, and smartphone viewports before release.

---

# PART V — LOAN PRODUCT AND CALCULATOR SYSTEM

## 10. Loan Product Management

### 10.1 Product Model Fields

| Field | Type | Description |
|---|---|---|
| `name` | CharField | Product name |
| `slug` | SlugField | SEO-friendly URL |
| `code` | CharField | Internal product code |
| `category` | ForeignKey | Product category |
| `short_description` | TextField | Card description |
| `description` | RichTextField | Full product description |
| `minimum_amount` | DecimalField | Minimum borrowing amount |
| `maximum_amount` | DecimalField | Maximum borrowing amount |
| `minimum_term` | PositiveIntegerField | Minimum duration |
| `maximum_term` | PositiveIntegerField | Maximum duration |
| `term_unit` | CharField | Days, weeks, or months |
| `interest_type` | CharField | Configured interest method |
| `interest_rate` | DecimalField | Published indicative rate |
| `calculation_method` | CharField | Flat, reducing balance, etc. |
| `eligibility` | RichTextField | Eligibility details |
| `requirements` | RichTextField | Required documents |
| `benefits` | RichTextField | Product benefits |
| `featured_image` | ImageField | Main product image |
| `icon` | CharField | Product icon identifier |
| `is_featured` | BooleanField | Homepage promotion |
| `is_active` | BooleanField | Product availability |
| `display_order` | PositiveIntegerField | Sorting |
| `meta_title` | CharField | SEO title |
| `meta_description` | TextField | SEO description |

Additional related models: `ProductFee`, `ProductRequirement`, `CalculatorConfiguration`.

### 10.2 Product Publishing Workflow

```
Draft → Pending Review → Approved → Published → Suspended / Archived
```

Material changes to rates, fees, eligibility, or contractual information must not become publicly active simply because a staff member changes a number. Use an approval workflow:

1. Product Manager creates or edits a product.
2. For material changes, the system creates a proposed version.
3. The proposed change records the previous value, new value, reason, and author.
4. The change is submitted to an authorised reviewer.
5. The reviewer approves or returns for revision.
6. The approved version is published with an effective date.
7. Historical configuration is preserved.

A suspended product stops accepting new applications. Historical applications retain their original product association and terms snapshot.

### 10.3 Administrative Product Functionality

Authorised product administrators can:

- Create, edit, archive, and delete products
- Activate and deactivate products
- Assign categories
- Configure loan ranges, repayment durations, and calculator settings
- Add eligibility requirements and required documents
- Configure fees and interest parameters
- Upload product imagery
- Feature products and change display order
- Preview product pages before publishing
- Manage product-specific FAQs

---

## 11. Loan Calculator Engine

### 11.1 Calculator Locations

- Homepage (embedded)
- Every product detail page
- Dedicated calculator page at `/loan-calculator/`

### 11.2 Calculator Inputs

- Loan product selection
- Principal amount
- Repayment duration
- Repayment frequency (where product supports it)
- Fees, insurance, and other applicable charges (retrieved from product configuration)

### 11.3 Supported Calculation Methods

1. Flat-rate interest
2. Reducing-balance interest
3. Fixed instalment amortisation
4. Interest-only repayment (where applicable)
5. Bullet repayment (where applicable)

Each product has its own approved calculator configuration. Do not assume all products use the same method.

### 11.4 Calculation Formulae

**Flat-rate:**

```
I = P × r × t
T = P + I + F
M = T / n
```

Where `P` = principal, `r` = periodic rate, `t` = periods, `F` = fees, `n` = instalments, `M` = monthly instalment.

**Reducing-balance:**

```
M = P × [i(1+i)^n] / [(1+i)^n − 1]
```

Where `P` = principal, `i` = monthly rate, `n` = number of monthly instalments.

**Use Python `Decimal` arithmetic for all monetary calculations. Never use floating-point for financial amounts.**

### 11.5 Backend Calculation Workflow

1. Browser sends selected product and inputs via HTMX POST.
2. Django retrieves the product and verifies it is active.
3. Django retrieves the approved calculator configuration.
4. Django validates the requested amount against product limits.
5. Django validates the repayment period and frequency.
6. Django determines the applicable calculation method.
7. Django calculates interest, fees, and total repayment.
8. Django generates an amortisation schedule where relevant.
9. Django returns a rendered result partial.
10. HTMX updates the results section without a full-page reload.

The browser must never supply the interest rate, fees, or calculation method. These values always come from the database.

### 11.6 Calculator Output

Display:
- Requested principal
- Interest rate and calculation method
- Repayment period
- Estimated periodic instalment
- Total interest
- Applicable fees
- Estimated total repayment
- Amortisation schedule (where relevant)
- Financial disclaimer

**Mandatory disclaimer:** *Calculator results are estimates provided for illustrative purposes. Actual loan terms, applicable charges, eligibility, and repayment obligations are subject to assessment and the final loan agreement.*

### 11.7 Calculator to Application Handoff

When a customer clicks Apply Now from the calculator, the application form automatically receives:
- Product
- Requested amount
- Repayment duration and frequency
- Estimated instalment
- Calculation reference

The customer does not re-enter these details. The backend revalidates the configuration when the application is submitted. A calculation reference is an estimate snapshot, not a loan approval or contractual commitment.

---

# PART VI — APPLICATION MANAGEMENT

## 12. Loan Application System

### 12.1 Application Channels

Applications may originate from:

1. Homepage Apply Now
2. Product detail pages
3. Central application page `/apply/`
4. Loan calculator
5. Contact enquiry conversion
6. Branch-specific enquiry
7. Staff-assisted walk-in registration
8. Future WhatsApp and approved integrations

All submissions are centralised in one application registry.

### 12.2 Multi-Step Application Form

**Step 1 — Product selection:**
- Loan product (may be pre-selected from product page or calculator)
- Requested loan amount
- Preferred repayment period
- Purpose of borrowing
- Preferred branch

**Step 2 — Customer information:**
- First name, middle name, last name
- Phone number, email
- County, town, residential address

**Step 3 — Employment or business information (conditional by product and customer type):**

*For salaried customers:*
- Employer, employment type, job title, monthly income, employment duration

*For business customers:*
- Business name, type, location, years in operation, estimated monthly revenue

*For asset-backed loans:*
- Asset type, description, ownership details

**Step 4 — Supporting documents (product-specific):**
- Required documents retrieved from the product configuration
- Distinguish documents needed at initial enquiry from those needed during formal assessment

**Step 5 — Consent and declaration:**
- Privacy notice acknowledgement
- Consent to be contacted
- Accuracy declaration
- Optional marketing preferences (must be separate from operational consent)

**Step 6 — Review and submission:**
- Summary of entered information
- Return to previous steps
- Correct errors
- Submit and receive reference number

Collect only information necessary for the actual application stage. Do not make sensitive financial documents mandatory at an initial marketing enquiry.

### 12.3 Application Reference Numbers

Format: `KC-APP-2026-000001`

Generate through a transaction-safe sequence mechanism — not `count() + 1`. References must remain unique under concurrent submissions.

### 12.4 Application Submission Workflow

1. Customer submits application.
2. Django validates in a database transaction.
3. Customer record is matched or created (see CRM section).
4. Unique application reference is generated.
5. Application status set to New.
6. Internal notification generated for relevant staff.
7. Customer receives acknowledgement (email and/or SMS where configured).
8. Application enters the staff queue.

### 12.5 Application Statuses

| Status | Description |
|---|---|
| New | Newly submitted |
| Contact Pending | Awaiting customer follow-up |
| Contacted | Customer successfully reached |
| Documents Requested | Additional documents needed |
| Under Review | Application being reviewed |
| Assessment | Financial assessment in progress |
| Referred | Escalated to another officer or branch |
| Approved | Approved by authorised decision-maker |
| Declined | Application declined |
| Withdrawn | Customer withdrew |
| Closed | Process completed |

Permitted status transitions must be enforced. A marketing officer must not be able to approve a loan application.

### 12.6 Application Administration Dashboard

```
APPLICATIONS
├── All Applications
├── New Applications
├── Unassigned Applications
├── My Applications
├── Contact Pending
├── Contacted
├── Documents Requested
├── Under Review
├── Referred
├── Approved
├── Declined
├── Withdrawn
├── Closed
└── Application Reports
```

**Listing columns:** Reference · Customer · Phone · Product · Amount · Branch · Status · Assigned officer · Date · Action

Support: search · filtering · sorting · pagination · bulk assignment (with permission) · export (with permission).

### 12.7 Application Detail Tabs

| Tab | Contents |
|---|---|
| Overview | Reference, date, product, amount, duration, status, assigned officer, preferred branch |
| Customer details | Full name, contact, location, employment/business info, existing customer link |
| Documents | Uploaded files, type, upload date, verification status, reviewer, comments |
| Activities | Submission, assignment, contact attempts, status changes, notes, follow-up history |
| Communications | Email history, SMS history, WhatsApp interactions |
| Internal notes | Staff observations, follow-up instructions, escalation comments |

Internal notes must never be exposed to customers.

### 12.8 Duplicate Application Handling

Implement configurable duplicate detection using:
- Mobile number
- Email address
- Product
- Recent application period

Do not silently reject a submission because of a prior application. Authorised staff review duplicate candidates and retain a record of each submission.

---

# PART VII — CRM

## 13. Customer Relationship Management

### 13.1 Purpose

The CRM is the central registry of all individuals and organisations that interact with Kitale Capital. It is not simply a list of loan applicants. It captures the complete relationship history of each customer: enquiries, applications, support tickets, branch visits, communications.

One person who enquires about a personal loan, later applies for a logbook loan, visits a branch, and raises a support ticket should have one customer profile linking all those interactions.

### 13.2 Customer Types

The following types are supported (non-exclusive — a customer may have multiple characteristics):

Individual · Salaried Employee · Business Owner · Business · Company · Institution · Organisation · Property Owner · Tenant · Vehicle Owner · Farmer

### 13.3 Customer Number Format

`KC-CUS-000001`

Generated via a transaction-safe sequence mechanism.

### 13.4 Customer Record Origins

- Public loan applications (automatic creation)
- Contact enquiries
- Branch enquiries
- Staff-assisted registration
- Support ticket submission
- Approved future integrations

### 13.5 Customer Matching

When a submission arrives, Django checks for an existing matching record before creating a new one.

**Matching rules:**
- Phone number is the primary matching signal.
- Email is a secondary matching signal.
- Name alone is insufficient to merge records.
- Two people with the same name must never automatically become one customer record.
- Use a confidence-scoring approach rather than automatic merging on a single field.
- Duplicate candidates are flagged for authorised staff review.

### 13.6 Customer Profile Sections

| Section | Contents |
|---|---|
| A. Personal information | Customer number, full name, phone, alternative phone, email, county, town, address, customer type |
| B. Business/employment | Employer, type, business name, location, income info (where lawfully collected) |
| C. Applications | All applications, product, amount, date, status, assigned officer |
| D. Enquiries | Contact and product enquiries, branch enquiries |
| E. Communications | Emails, SMS, WhatsApp, contact attempts, responses |
| F. Support history | Tickets, complaints, resolution history |
| G. Internal notes | Staff observations, follow-up instructions |
| H. Consent and preferences | Communication preferences, marketing consent, consent history, privacy notices |

Sensitive fields are visible only to authorised roles.

### 13.7 Customer Management Actions

Authorised staff can: register customers · edit details · view history · add notes · update contact info · record communication preferences · view linked applications · view support records · flag duplicate candidates · request record corrections.

Ordinary users must not permanently delete records subject to legal retention requirements.

---

# PART VIII — BRANCH MANAGEMENT

## 14. Branch System

### 14.1 Branch Model Fields

`name` · `code` · `slug` · `county` · `town` · `physical_address` · `postal_address` · `telephone` · `email` · `latitude` · `longitude` · `operating_hours` · `branch_manager` · `featured_image` · `description` · `is_active`

### 14.2 Public Branch Directory

Features:
- Branch cards (name, town, county, address, telephone, email, hours, image, directions, Contact CTA)
- Search by name or town
- Filter by county and operational status
- Individual branch pages at `/branches/<slug>/`

Branch detail pages include: overview, address, telephone, email, operating hours, map link, directions, services available, branch-specific enquiry form.

Do not make mapping APIs a mandatory dependency. The directory must remain usable if an external map service is unavailable.

### 14.3 Administrative Branch Management

Dashboard structure:
```
BRANCH MANAGEMENT
├── All Branches
├── Add Branch
├── Branch Locations
├── Branch Managers
├── Branch Staff
├── Operating Hours
├── Branch Enquiries
├── Branch Applications
└── Branch Reports
```

Branch creation workflow: name → code → county/town → address → contact info → operating hours → coordinates → image → manager assignment → save → activate → visible in public directory.

### 14.4 Branch Data Scoping

Branch managers see only records associated with their branch. This restriction is enforced at the ORM queryset level, not by hiding UI elements.

Applications and enquiries may carry separate branch associations: customer-selected branch, branch handling the enquiry, branch responsible for follow-up.

### 14.5 Branch Reporting

- Applications by branch
- Enquiries by branch
- Applications by product and branch
- Follow-up performance
- Open support tickets by branch
- Staff workload by branch

---

# PART IX — CUSTOMER SUPPORT

## 15. Support Ticket System

### 15.1 Ticket Submission — `/support/`

Customer provides: name · phone · email (optional) · support category · subject · message · related application reference (optional) · preferred contact method · optional attachment.

Support categories: Application enquiry · Application status · Product information · Repayment enquiry · Branch assistance · Technical issue · Complaint · Other.

### 15.2 Ticket Reference Format

`KC-TKT-2026-000001`

Customer receives this reference immediately upon successful submission.

### 15.3 Ticket Statuses

| Status | Meaning |
|---|---|
| Open | Newly submitted |
| Assigned | Officer allocated |
| In Progress | Being handled |
| Awaiting Customer | More information needed from customer |
| Escalated | Referred to another team or department |
| Resolved | Issue addressed |
| Closed | Case formally closed |
| Reopened | Customer or staff reports unresolved |

### 15.4 Ticket Management Dashboard

Each ticket record shows: reference · customer · category · subject · priority · assigned officer · branch · status · submission date · last activity.

Staff can: open a ticket · review customer info and linked applications · assign an officer · set priority · respond to the customer · add internal notes · request more information · escalate · resolve · close.

### 15.5 Conversation Threads

Each ticket has a conversation thread with strict separation:
- Public customer messages
- Staff responses visible to the customer
- Internal notes (never visible to the customer)

### 15.6 Complaints Management

Formal complaints have additional tracking: category · date received · responsible department · investigating officer · investigation details · resolution · escalation history · resolution date · customer notification · reopening status.

Complaints must not be silently closed by the officer responsible for investigating them where policy requires independent review.

### 15.7 Service-Level Management

Configure targets by ticket category and priority:
- Initial acknowledgement target
- First-response target
- Resolution target
- Escalation target

Overdue tickets and pending actions are highlighted in the dashboard.

---

## 16. Contact Enquiry Management

### 16.1 Contact Form — `/contact/`

Fields: full name · phone · email · enquiry category · subject · message · preferred branch · preferred response method · privacy acknowledgement.

Categories: General enquiry · Loan enquiry · Existing customer · Branch enquiry · Partnership · Complaint · Other.

### 16.2 Enquiry Dashboard

```
CONTACT ENQUIRIES
├── All Enquiries
├── New
├── Unassigned
├── Assigned
├── In Progress
├── Awaiting Response
├── Resolved
├── Closed
└── Reports
```

Enquiries are separated from loan applications and formal support tickets. All three types may link to the same CRM customer record.

---

# PART X — CMS DASHBOARD

## 17. CMS Architecture

The CMS is an independent website management environment.

**URL:** `/cms/` · **Login:** `/cms/login/`

Its purpose is to give the communications and marketing team complete control over the public website without requiring a developer. CMS users do not see customer financial records, loan applications, or internal CRM information.

### 17.1 CMS Navigation Structure

**1. Website Overview**
- Dashboard, website statistics, recent content updates, drafts awaiting publication, scheduled publications, recent activity

**2. Website Pages**
- All pages, create page, edit pages, page categories, sections and layouts, drafts, published, archived

**3. Website Content**
- Homepage, About, Company Profile, Mission/Vision/Values, Leadership, Corporate Governance, Why Choose Us, FAQs, Testimonials, Partners

**4. News & Updates**
- Articles, press releases, announcements, events, categories, tags, featured articles, scheduled posts, archived articles

**5. Corporate Social Responsibility**
- CSR overview, initiatives, community projects, environmental, education, financial literacy, news, photo gallery

**6. Contact Information**
- Head office, telephone numbers, email addresses, social media accounts, working hours

**7. Media Library**
- Images, videos, documents, logos/branding, upload, categories, alt text, file management

**8. Website Navigation**
- Main menu, header navigation, footer navigation, dropdowns, quick links, social media links

**9. SEO Management**
- Page SEO, article SEO, meta titles, meta descriptions, Open Graph images, URL slugs, XML sitemap, robots.txt, redirect management

**10. Website Configuration**
- Identity, logo/favicon, theme settings, homepage config, footer config, contact details, social media, cookie notice, legal pages

**11. CMS Administration**
- CMS users, roles/permissions, content approval workflow, publishing schedule, activity logs, CMS settings

### 17.2 Content Publishing Workflow

1. Editor creates content (announcement, article, page section, etc.).
2. Content is saved as a draft (not publicly visible).
3. Designated reviewer checks and approves the content.
4. Authorised publisher publishes immediately or schedules publication.
5. Content automatically appears on the public website.

This workflow applies to pages, news articles, CSR initiatives, press releases, and all managed content.

### 17.3 Dynamic Homepage Management

The homepage is constructed from independently manageable sections. No source code changes are needed for routine content updates.

Each homepage section has: enabled/disabled status · display order · heading · subheading · content · images · CTA text · CTA destination.

Sections: Hero banner · Featured products · Company introduction · Why choose us · How it works · Calculator promotion · Branch highlights · Testimonials · Latest articles · FAQ highlights · CTA banners.

### 17.4 Banner Management

- Upload desktop and mobile banner variants
- Configure heading, text, and CTA
- Set start and end publication dates
- Enable/disable banners
- Change display order

Use responsive image variants. Do not load full-size desktop banners on mobile.

### 17.5 Navigation Management

Authorised administrators configure: main navigation · footer navigation · product menus · resource menus · external links.

Validate internal and external URL destinations. Restrict dangerous URL schemes.

### 17.6 CMS User Roles

| Role | Responsibilities |
|---|---|
| CMS Super Administrator | Full CMS control |
| Website Administrator | Manage website settings and content |
| Content Editor | Create and edit content |
| Content Reviewer | Review and approve submissions |
| Publisher | Publish and schedule content |
| Media Manager | Manage images, videos, and documents |
| SEO Manager | Manage search engine settings |

A CMS user must not automatically gain access to customer financial records, loan applications, or internal CRM data.

---

# PART XI — ADMINISTRATION DASHBOARD

## 18. Administration Dashboard Architecture

**URL:** `/administration/` · **Login:** `/administration/login/`

This is the primary internal operational environment used by management, customer service staff, branch officers, loan officers, and administrators.

Use a **custom Django dashboard** for all operational users. Django Admin remains available for superuser-level technical administration only.

### 18.1 Dashboard KPIs

| Metric | Description |
|---|---|
| Total customers | All registered customer records |
| New applications | Submissions in the current period |
| Pending follow-ups | Applications awaiting staff action |
| Open support tickets | Unresolved customer requests |
| Active products | Published financing products |
| Active branches | Operating branches |
| Recent activity | Latest administrative actions |

Dashboard figures must be computed from actual database records. No hardcoded numbers in production.

### 18.2 Dashboard Charts

- Applications by month
- Applications by product
- Applications by status
- Enquiries by source
- Branch performance
- Support ticket trends

### 18.3 Administration Sidebar Navigation

```
OVERVIEW
  Dashboard · Analytics

CUSTOMERS
  Customers · Enquiries · Applications · Follow-ups

PRODUCTS
  Loan Products · Categories · Calculator Settings

OPERATIONS
  Branches · Support Tickets · Contact Enquiries

CONTENT MANAGEMENT
  Pages · Homepage Sections · Banners · FAQs
  Blog · Testimonials · Resources · Navigation Menus

COMMUNICATIONS
  Notifications · Email Templates · SMS Templates · Newsletter

REPORTS
  Application Reports · Product Reports · Branch Reports
  Customer Reports · Support Reports

SYSTEM
  Staff Users · Roles & Permissions · Activity Logs
  Site Settings · Integrations · Security Settings
```

### 18.4 Additional Internal Modules

| Module | Main functionality |
|---|---|
| Tasks & Follow-ups | Assign work, reminders, deadlines, follow-up activities |
| Staff & HR Administration | Staff records, departments, branch assignments, account status |
| Documents Management | Secure customer and application document storage |
| Communications Centre | Email, SMS, WhatsApp, internal notifications |
| Marketing & Campaigns | Campaigns, customer segmentation, communication tracking |
| Customer Feedback | Surveys, ratings, feedback analysis |
| Audit & Activity Logs | Track user actions and changes across the system |
| Workflow Management | Configure application and support processes |
| Integrations | External APIs, payment, communication services |
| Financial Operations | Future loan disbursements, repayments, reconciliation |

Access to these modules is controlled by role permissions.

### 18.5 Administration User Roles

| Role | Access |
|---|---|
| Super Administrator | Full system access |
| System Administrator | Technical configuration |
| Website Manager | CMS and website content |
| Marketing Manager | Banners, blog, campaigns |
| Product Manager | Product information and configuration |
| Application Officer | Application enquiries and follow-ups |
| Branch Manager | Branch-specific operational records |
| Customer Support Officer | Customer support and enquiries |
| Reports Officer | Authorised reporting access |
| Content Editor | Page and article content |

A user may hold multiple roles.

---

# PART XII — AUTHENTICATION AND PERMISSIONS

## 19. Authentication Architecture

The two dashboards share Django authentication infrastructure but have separate login routes, permission groups, and sessions.

### 19.1 Implementation

- **Custom user model** — establish before the first database migration.
- Secure password hashing and strong password policies.
- Password reset via email.
- Login throttling and account lockout.
- Optional two-factor authentication for privileged users.
- Session management with configurable expiry.
- Logout from all sessions.
- Account activation and deactivation.

### 19.2 Authorisation Principles

- Role-based permissions using Django Groups.
- Branch-level data scoping enforced at the ORM queryset level.
- Application and ticket ownership restrictions.
- Restricted document access.
- Sensitive information masking by role.
- Audit trails for sensitive operations.

**Never rely solely on hiding buttons in the frontend. Every view, form submission, HTMX endpoint, and API endpoint must enforce server-side permission checks.**

### 19.3 Role to Environment Mapping

| User role | CMS access | Administration access |
|---|---|---|
| CMS Administrator | Full | None by default |
| Content Editor | Content editing | None |
| Content Publisher | Publishing | None |
| CEO / Management | Optional read access | Management access |
| CRM Officer | None | CRM |
| Loan Officer | None | Assigned applications |
| Branch Manager | None | Own branch operations |
| Customer Support Officer | None | Support |
| System Administrator | Technical CMS access | Technical administration |

### 19.4 Object-Level Restrictions

Examples that must be enforced at the ORM layer:
- A branch manager accesses only records assigned to their branch.
- A customer support officer does not automatically access all financial application documents.
- A marketing editor cannot modify financial product rates.
- A content editor cannot create staff accounts.
- Only authorised administrators can publish material changes to financial products.

---

# PART XIII — DATABASE DESIGN

## 20. MySQL Database Architecture

**Engine:** MySQL 8.0+ · InnoDB · utf8mb4 character set  
**Confirm** the actual cPanel-supported MySQL or MariaDB version before finalising production configuration.

### 20.1 Configuration Requirements

- InnoDB storage engine
- utf8mb4 character set
- Appropriate indexes on frequently queried fields
- Foreign key constraints
- `DecimalField` for all monetary amounts
- Explicit transaction boundaries
- Django migrations for all schema changes
- Timezone-aware datetime fields

### 20.2 Principal Database Entities

| Application | Key models |
|---|---|
| Core | SiteSettings, NavigationMenu, NavigationItem |
| Pages | Page, PageSection |
| Products | Product, ProductCategory, ProductFee, ProductRequirement |
| Calculators | CalculatorConfiguration, CalculationRecord |
| Customers | Customer, CustomerConsent, CustomerNote |
| Applications | LoanApplication, ApplicationDocument, ApplicationActivity, FollowUp |
| Branches | Branch, BranchOperatingHour |
| Contact | ContactEnquiry |
| Support | SupportTicket, SupportMessage, TicketAttachment |
| FAQs | FAQ, FAQCategory |
| Blog | Article, ArticleCategory, Tag |
| Testimonials | Testimonial |
| Marketing | Banner, Campaign, NewsletterSubscriber |
| Notifications | Notification, NotificationTemplate, NotificationLog |
| Accounts | StaffProfile, StaffBranch |
| Audit | AuditLog |

### 20.3 Database Design Rules

- Use UUIDs or carefully generated public identifiers for externally exposed references.
- Use internal integer primary keys for database joins.
- Add unique constraints to reference number fields.
- Add indexes on: phone, email, status, branch, submission date, and other frequently filtered fields.
- Use soft deletion or archival for operational records — do not hard-delete applications, customers, or documents subject to legal retention requirements.
- Record all timestamps using timezone-aware Django fields.
- Use `Decimal` arithmetic for all financial values.
- Implement explicit data retention policies.

### 20.4 Reference Number Generation

```
KC-APP-2026-000001   (Loan applications)
KC-CUS-000001        (Customers)
KC-TKT-2026-000001   (Support tickets)
KC-ENQ-2026-000001   (Contact enquiries)
```

Generate via a transaction-safe sequence mechanism. `count() + 1` is not safe under concurrent submissions.

---

# PART XIV — SECURITY AND COMPLIANCE

## 21. Security Architecture

The platform will handle personal information, employment details, customer contacts, and potentially sensitive financial documents. Security must be designed in from the beginning, not retrofitted.

### 21.1 Application Security Controls

| Area | Implementation |
|---|---|
| CSRF | Django CSRF middleware on all forms |
| XSS | Django template autoescaping |
| SQL injection | Django ORM and parameterised queries only |
| Clickjacking | X-Frame-Options header |
| HTTPS | SSL certificate mandatory in production |
| Session security | Secure and HttpOnly cookies |
| Passwords | Django password hashers with strong policy |
| Upload security | Extension + MIME validation, private storage, randomised filenames |
| Login protection | Rate limiting, throttling, optional 2FA |
| API security | Authentication and permission checks on all endpoints |
| Audit | Full administrative activity logs |

### 21.2 File Upload Security

Customer documents require special treatment:

- Allowed file extensions whitelist
- MIME-type verification independent of file extension
- Maximum upload size limits
- Randomised storage filenames
- File content validation
- Malware scanning where infrastructure permits
- Private document storage (never under publicly served media URLs)
- Authorised download views with access logging
- Document retention and deletion policies

### 21.3 Rate Limiting and Abuse Prevention

Protect: application forms · contact forms · login endpoints · password reset · newsletter subscriptions · calculator endpoints · public search endpoints.

Use rate limiting, honeypot fields, and CAPTCHA where justified. Avoid CAPTCHA on every normal website interaction.

### 21.4 Audit Logging

Log all sensitive operations: record creation · record modification · status changes · document access · staff logins · permission changes · configuration changes.

Audit logs must be tamper-resistant and accessible to authorised administrators only.

---

## 22. Kenyan Legal and Regulatory Considerations

Before launching, Kitale Capital must establish its legal entity, the financing activities it will undertake, the products it will offer, and the applicable licensing arrangements.

**Applicable frameworks include:**

1. **Data Protection Act, 2019** — obligations for data controllers and processors, lawful basis for processing personal data, consent requirements, data subject rights, breach notification.
2. **Digital Credit Providers Regulations** — where the business falls within CBK's jurisdiction.
3. **Central Bank of Kenya requirements** — confirm licensing obligations before offering credit products.
4. **Credit Reference Bureau** — reporting obligations where applicable.
5. **Consumer protection obligations** — disclosure of interest rates, fees, and charges.
6. **Anti-money laundering / KYC** — customer due diligence requirements where applicable.
7. **Electronic communications and consent** — PECR-equivalent obligations for SMS and email marketing.

**Critical rule:** Product naming (loan, credit facility, salary advance, business financing) does not change regulatory classification. Obtain qualified legal and regulatory advice before offering regulated financial services.

**Key official resources:**
- Office of the Data Protection Commissioner: https://www.odpc.go.ke
- Central Bank of Kenya: https://www.centralbank.go.ke
- Kenya Law: https://new.kenyalaw.org

---

# PART XV — DEPLOYMENT AND INFRASTRUCTURE

## 23. Deployment Architecture

### 23.1 Production Environment

- **Hosting:** cPanel shared hosting
- **Application server:** Phusion Passenger (via cPanel Python Application)
- **Web server:** cPanel-managed Apache
- **Database:** MySQL 8.0+ (confirm available version on target cPanel)
- **Static files:** Django staticfiles collected to a designated directory; WhiteNoise for serving where appropriate
- **Document storage:** Private storage directory outside publicly served paths

### 23.2 Environment Configuration

```
.env.example        # Template for required environment variables
.env.development    # Local development overrides (never committed)
.env.production     # Production values (managed via cPanel environment)
```

Never hardcode credentials, API keys, database passwords, or secret keys in source code.

### 23.3 Deployment Scripts

| Script | Purpose |
|---|---|
| `setup_local.sh` | Set up local development environment |
| `build_assets.sh` | Compile Tailwind CSS and static assets |
| `check_deployment.sh` | Pre-deployment validation checks |
| `deploy_production.sh` | Production deployment steps |
| `backup_database.sh` | Database backup before migrations |

### 23.4 Build Pipeline

Tailwind CSS must be compiled from source (`static/src/css/input.css`) to `static/dist/`. Do not commit uncompiled CSS or rely on CDN Tailwind in production.

Asset compilation must be part of the deployment checklist.

---

# PART XVI — FUTURE EXTENSIONS

## 24. Planned Future Capabilities

The architecture is designed to accommodate the following additional environments and modules without rebuilding the platform:

### 24.1 Customer Portal (Phase 2)

A fourth authenticated environment for customers:
- Secure customer login and registration
- Application status tracking
- Document upload
- Statement viewing
- Repayment history (once lending module is introduced)
- Support ticket submission and tracking
- Communication preferences management

Suggested URL: `/portal/`

### 24.2 Full Lending Operations Module (Phase 3)

- Full underwriting workflow
- Credit assessment and scoring
- Loan approval with digital agreements
- Loan disbursement management
- Repayment tracking and scheduling
- Collections and default management
- Reconciliation

This module requires separate legal authorisation, regulatory clearance, and operational readiness before activation.

### 24.3 Integrations Roadmap

| Integration | Purpose |
|---|---|
| SMTP (immediate) | Application and customer email notifications |
| SMS gateway | Confirmation and follow-up SMS |
| WhatsApp Business API | Customer communication channel |
| M-Pesa / Daraja API | Future repayment and disbursement |
| CRB (Credit Reference Bureau) | Future credit checking |
| Google Maps | Branch location display |
| USSD gateway | Future mobile self-service |

### 24.4 Analytics and Reporting Enhancements

- Customer acquisition funnel analytics
- Product performance dashboards
- Application conversion tracking
- Branch performance metrics
- Staff productivity reporting
- Campaign effectiveness measurement

---

# PART XVII — DEVELOPMENT PRIORITIES AND BUILD ORDER

## 25. Recommended Build Sequence

The recommended implementation sequence minimises rework and ensures critical foundations are in place before dependent modules.

### Phase 1 — Foundation

1. Project setup: config, settings structure, `.env` templates
2. **Custom user model** — must be created before any other migration
3. Tailwind CSS + DaisyUI build pipeline
4. Base templates: public, CMS, administration
5. Django authentication (login, logout, password reset)
6. Core models: Customer, Product, Branch
7. Private storage configuration

### Phase 2 — Public Website

1. Homepage (all sections, database-driven)
2. Loan products catalogue and product detail pages
3. Loan calculator engine and HTMX integration
4. Multi-step application form
5. Branch directory and detail pages
6. Contact and FAQ pages
7. Blog and resources
8. Corporate pages (About, CSR, How to Apply, Legal)

### Phase 3 — Administration Dashboard

1. Dashboard overview and KPIs
2. Application management (listing, detail, assignment, status workflow)
3. CRM (customer profiles, history, notes)
4. Product management (CRUD, approval workflow, calculator config)
5. Branch management
6. Support ticket system
7. Contact enquiry management

### Phase 4 — CMS Dashboard

1. Page management (CRUD, draft/publish workflow)
2. Homepage section management
3. News and announcements
4. CSR management
5. Media library
6. SEO management
7. Navigation management
8. CMS user and role management

### Phase 5 — Communications and Reporting

1. Email notifications (application acknowledgement, assignment, status changes)
2. SMS integration
3. Application and customer reports
4. Branch performance reports
5. Support reports

### Phase 6 — Hardening and Launch Preparation

1. Rate limiting and form protection
2. Security audit and penetration testing
3. WCAG 2.2 AA accessibility review
4. Performance optimisation
5. Cross-device and cross-browser testing
6. Legal page content review
7. Production deployment and monitoring setup

---

## 26. Critical Implementation Decisions

The following decisions must be made correctly at the start and cannot easily be changed later:

| Decision | Requirement |
|---|---|
| Custom user model | Must be created before the first database migration. Changing it later requires significant data migration work. |
| Private storage for documents | Configure from day one. Retrofitting private storage after documents are uploaded to public paths risks data exposure. |
| Decimal arithmetic for money | Use Python `Decimal` throughout. Introduce this rule in code review from the start. |
| Reference number generation | Implement transaction-safe sequences before the application form is live. |
| Branch-level queryset scoping | Enforce at the ORM layer in model managers or querysets, not in view logic. |
| Settings separation | Never import `base.py` settings into views or apps. Use `django.conf.settings`. |
| URL namespaces | CMS and Administration must use separate Django URL namespaces and application names from the start. |
| HTMX CSRF | All HTMX requests that mutate data must include the CSRF token. Configure HTMX headers globally. |

---

*End of specification — Version 2.0 · 17 December 2026*

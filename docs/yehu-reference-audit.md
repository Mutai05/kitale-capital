# Yehu reference audit and Kitale Capital shell redesign

## Scope and evidence

The reference site was reviewed at [yehu.org](https://yehu.org/), including its desktop menu, compact-screen drawer, homepage, footer, and live page content. The crawl used Yehu's `page-sitemap.xml` and `post-sitemap.xml` plus internal links found on the homepage:

- All 33 page/post sitemap entries returned HTTP 200.
- 43 homepage-linked internal paths were fetched; all returned HTTP 200. This set includes the loan category and individual product detail pages that are not in the page/post sitemap.
- The additional sitemap entries for nine board biographies, the News & Events archive, and three tag archives were fetched; all returned HTTP 200. The 16 project-sitemap entries duplicate the product detail URLs already found from the homepage.
- The sitemap index also exposes 30 header-template and 15 footer-template variants. These are theme-builder component records, not visitor-facing pages in the public navigation; they were recorded as implementation assets rather than treated as 45 additional customer journeys.
- The main page families and interactive elements were checked from their page titles, heading hierarchy, forms, and calls to action. This was not a content audit of the accuracy of Yehu's lending terms.

The design patterns below are structural references only. Kitale Capital keeps its existing navy, emerald, gold, typography, and component language.

## Yehu header, menus, and footer

### Header structure

1. A narrow utility strip puts the support phone, email, working hours, and social links above the primary navigation.
2. The main navigation gives the logo its own left anchor, then groups pages under descriptive dropdowns: **Who We Are**, **Products & Services**, and **Media Centre**. Standalone destinations such as **Yehu App**, **Careers**, **Downloads**, and **Contact Us** stay directly accessible.
3. A prominent **Apply For a Loan** action sits apart from the navigation on wide screens.
4. On smaller screens the desktop row gives way to a menu button and a side drawer. The drawer groups related destinations rather than flattening every page into the main row.

The inspected reference makes a useful distinction between utility information, primary wayfinding, and the conversion action. One issue observed in the reference's small-screen drawer is that a floating chat prompt can cover menu content; Kitale's drawer therefore keeps its own content and actions contained and scrollable.

The **Editorials** menu entry currently points to `#` rather than a real destination. This is a useful reminder to keep Kitale's navigation tied to working routes instead of copying placeholder links.

### Footer structure

Yehu's footer closes the page with practical, reusable information rather than another generic link list:

- direct phone, email, address, and opening hours;
- a short organization description and social links;
- distinct **Useful Links** and **What We Do** groups;
- recent articles and a separate legal/copyright row.

The content is relevant to the task at hand: contact and branch information reduce uncertainty, the services list provides a second route into products, recent stories establish credibility, and the legal row gives compliance links a predictable home.

### Homepage content sequence

The homepage links organization context and performance metrics to product cards, services, mobile banking, a loan CTA, FAQs, news, testimonials, certification, and development partners. The section sequencing moves from trust and product discovery to service detail and proof. This provides a useful model for other Kitale pages: lead with the page's job, expose a next action, then support it with relevant detail and trust signals.

## Yehu page inventory

The following inventory covers the sitemap page/post URLs and the additional product routes linked from the homepage. Page titles/headings were inspected on the live site; related pages are grouped where they share one content purpose and template.

### Homepage and organization

| Page | Purpose and observed content |
|---|---|
| [Home](https://yehu.org/) | Introduces the institution and its experience, then links to loans, services, mobile banking, application action, FAQs, news, testimonials, certification, and partners. |
| [About Us](https://yehu.org/about-us/) | Explains organizational beginnings, achievements, story, customer value proposition, and differentiation. |
| [Mission, Vision & Core Values](https://yehu.org/mission-vision-and-core-values/) | States the mission, vision, values, service charter, and rural-transformation purpose. |
| [Testimonials](https://yehu.org/testimonials/) | Shares member stories and an impact journey as social proof. |
| [Board of Directors](https://yehu.org/board-of-directors/) | Introduces board governance and leadership through profiles. |
| [Management Team](https://yehu.org/management-team/) | Lists the leadership team and links to individual biographies. |
| [Partners & Affiliates](https://yehu.org/partners-and-affiliates/) | Shows development and institutional partners through logos and partner context. |
| [FAQs](https://yehu.org/faqs/) | Answers common customer questions and directs visitors toward contact/support. |
| [CSR](https://yehu.org/csr/) | Documents corporate-social-responsibility programs and community impact. |
| [From CEO's Desk](https://yehu.org/from-ceos-desk/) | Publishes the CEO message and leadership perspective. |

Management profile pages found in the sitemap:

- [Adet N. Kachi](https://yehu.org/management-team/adet-n-kachi/)
- [Bernice Githinji](https://yehu.org/management-team/bernice-githinji/)
- [Daisy Achieng](https://yehu.org/management-team/daisy-achieng/)
- [Gertrude N. Waruingi](https://yehu.org/management-team/gertrude-n-waruingi/)
- [Joy W. Karanja](https://yehu.org/management-team/joy-w-karanja/)
- [Juma M. Dalluh](https://yehu.org/management-team/juma-m-dalluh/)
- [Kirigha Nicanori](https://yehu.org/management-team/kirigha-nicanori/)

Each biography exists to provide the person's role and background; the listing is the discovery page and the profile is the detail page.

The board page also links to individual board biographies, whose nine sitemap routes were loaded:

- [Moses Buyuka](https://yehu.org/yehu-team/mr-moses-buyuka/)
- [Anne Mwasi](https://yehu.org/yehu-team/ms-anne-mwasi/)
- [Susan Waceke Mutuiru](https://yehu.org/yehu-team/ms-susan-waceke-mutuiru/)
- [Jeth Wanjiku Maina](https://yehu.org/yehu-team/ms-jeth-wanjiku-maina/)
- [Yusuf Oreu Lugogo](https://yehu.org/yehu-team/mr-yusuf-oreu-lugogo/)
- [Pamela Nyakoah Osore Bissem](https://yehu.org/yehu-team/ms-pamela-nyakoah-osore-bissem/)
- [Adet N. Kachi](https://yehu.org/yehu-team/mr-adet-n-kachi/)
- [Rita Lugogo](https://yehu.org/yehu-team/dr-rita-lugogo/)
- [Nabil Adamjee](https://yehu.org/yehu-team/mr-nabil-adamjee/)

Each biography has a person-specific title and an "About" section; these are profile-detail pages rather than separate service journeys.

### Financing and services

| Page | Purpose and observed content |
|---|---|
| [Loan Products](https://yehu.org/loan-products/) | Catalogue of financing options, with product cards leading to individual product details. |
| [Loan Pricing](https://yehu.org/loan-pricing/) | Explains pricing across business, mobile, consumer, agriculture, and green-energy loan groups. |
| [Loan Calculator](https://yehu.org/loan-calculator/) | Estimates a repayment structure and documents assumptions such as periods and rounding. |
| [Mobile Banking](https://yehu.org/mobile-banking/) | Explains mobile transfers and account-to-M-Pesa services. |
| [Capacity Building](https://yehu.org/capacity-building/) | Describes business skills, financial literacy, governance, and related customer-support services. |
| [Yehu App](https://yehu.org/yehu-app/) | Promotes app downloads and provides app terms and conditions. |

Individual loan pages share a detail-page purpose: name the product, explain the customer/business need, and provide a loan application action. The 16 homepage-linked detail routes were:

- [Agriculture Cereals Loan](https://yehu.org/yehu-products/agriculture-cereals-loan/)
- [Asset Loan](https://yehu.org/yehu-products/asset-loan/)
- [Business Loan](https://yehu.org/yehu-products/business-loan/)
- [Dairy Farming Loan](https://yehu.org/yehu-products/dairy-farming-loan/)
- [Elimu Loan](https://yehu.org/yehu-products/elimu-loan/)
- [Emergency Loan](https://yehu.org/yehu-products/emergency-loan/)
- [Goat Meat Loan](https://yehu.org/yehu-products/goat-meat-loan/)
- [Green Energy Loan](https://yehu.org/yehu-products/green-energy-loan/)
- [Horticulture Loan](https://yehu.org/yehu-products/horticulture-loan/)
- [Horticulture Fruit Value Chain Loan](https://yehu.org/yehu-products/horticulture-mango-oranges-fruit-value-chain-loan/)
- [Mabati Loan](https://yehu.org/yehu-products/mabati-loan/)
- [Poultry Broiler & Kienyeji Loan](https://yehu.org/yehu-products/poultry-broiler-kienyeji-loan/)
- [Sikukuu Loan](https://yehu.org/yehu-products/sikukuu-loan/)
- [Top Up Loan](https://yehu.org/yehu-products/topup-loan/)
- [Maji Ni Uhai Loan](https://yehu.org/yehu-products/water-loan/)
- [Yehu Cash Loan](https://yehu.org/yehu-products/yehu-cash-loan/)

The associated [Loan Products category](https://yehu.org/yehu-products-category/loan-products/) groups those individual details.

### Media, downloads, and service pages

| Page | Purpose and observed content |
|---|---|
| [News & Events](https://yehu.org/news-and-events/) | Lists organization updates and event stories. |
| [Blog](https://yehu.org/blog/) | Provides article discovery, recent posts, archives, categories, and tags. |
| [Mombasa Business Awards 2024](https://yehu.org/mombasa-business-awards-2024/) | Individual award/news story with post navigation and comments. |
| [We Have Done It Again](https://yehu.org/we-have-done-it-again/) | Individual organization milestone story. |
| [Environmental Day](https://yehu.org/environmental-day/) | Individual environmental/community story. |
| [Digital and Virtual Service Delivery](https://yehu.org/digital-and-virtual-service-delivery/) | Individual service-delivery and digital transformation story. |
| [News & Events category archive](https://yehu.org/category/news-events/) | Groups the published news stories under their editorial category. |
| [Awards tag archive](https://yehu.org/tag/awards/) | Filters articles about awards. |
| [Digital tag archive](https://yehu.org/tag/digital/) | Filters articles about digital delivery. |
| [Environment tag archive](https://yehu.org/tag/environment/) | Filters environmental stories. |
| [Gallery](https://yehu.org/gallery/) | Visual record of community and organization activities. |
| [Downloads](https://yehu.org/downloads/) | Downloadable resources and documents. |
| [Careers](https://yehu.org/careers/) | Explains employment opportunities and lists job adverts. |
| [Contact Us](https://yehu.org/contact-us/) | Provides head-office contacts, working hours, office locations, and contact forms. |

## Kitale Capital public-page map

Kitale Capital's public routes already cover the same visitor jobs, using local routes and workflows:

| Visitor job | Kitale Capital routes |
|---|---|
| Discover the institution | `/`, `/about/` |
| Understand a financing product | `/loans/`, `/loans/<slug>/`, `/loan-calculator/`, `/how-to-apply/` |
| Start and complete an application | `/apply/`, the step 2–5 routes, `/apply/review/`, and the received/confirmation route |
| Find local or digital service | `/branches/`, `/branches/<slug>/`, `/support/`, `/contact/` |
| Learn before applying | `/faqs/`, `/resources/`, `/resources/<slug>/`, `/loans/pricing/`, `/testimonials/` |
| Resolve a service issue | `/support/`, `/support/complaint/`, and their confirmation pages |
| Manage an existing relationship | `/portal/` and its login, application, support, and profile routes |
| Maintain public content | CMS-managed pages, FAQs, articles, banners, and navigation, surfaced through the same public base template |

## Yehu vs. Kitale: page coverage and decisions

| Yehu page family | Kitale coverage | Decision |
|---|---|---|
| Home and About | `/` and `/about/`; About includes the purpose and mission/vision/values content | Keep. No separate values page is needed for the current site structure. |
| Testimonials | Featured, consent-confirmed stories can appear on the homepage; there was no full archive | Add `/testimonials/`, displaying only active records with confirmed consent. |
| Board, management, partners | No dedicated directory pages or approved directory data are present | Do not invent names or affiliations. Add such pages only if approved profiles and partner details are supplied. |
| FAQs and contact | `/faqs/`, `/contact/`, `/support/`, and complaint workflows | Keep; Kitale already has more useful service-resolution paths than the reference. |
| Loan products and calculator | `/loans/`, `/loans/<slug>/`, `/loan-calculator/`, and the application flow | Keep. Add a dedicated pricing/fees comparison at `/loans/pricing/`; it reads published product rates and active fee records. |
| Mobile banking, app, capacity building | No matching service or approved product information is represented in Kitale's public routes | Do not advertise a service that is not represented in the product and service records. |
| News, events, CEO messages, gallery, downloads | `/resources/` and article details cover editorial information; there is no approved media/download inventory | Keep resources. Do not add thin or empty galleries, job, CEO, or download pages without real content and an operational use case. |
| CSR and campaigns | Kitale previously exposed `/corporate-responsibility/` and `/campaigns/`, including a homepage campaign section | Remove both public destinations and navigation entries. Preserve campaign administration records; do not delete stored data. |
| Branches and existing-customer services | Kitale has branch listing/details, account portal, applications, and support workflows | Keep; these are core customer tasks beyond the reference's page inventory. |

### Kitale public routes by visitor task

- **Discover and compare:** `/`, `/about/`, `/loans/`, `/loans/<slug>/`, `/loans/pricing/`, `/testimonials/`.
- **Plan and apply:** `/loan-calculator/`, `/how-to-apply/`, `/apply/` and its steps, review, and confirmation.
- **Get help:** `/branches/` and branch details, `/contact/`, `/support/`, complaint and confirmation pages, `/faqs/`.
- **Learn and manage an account:** `/resources/` and article details, `/portal/` login and account workflows, and approved CMS-managed pages.
- **Utility pages:** newsletter signup/unsubscribe and form success/confirmation pages support a visitor workflow; they are not redundant marketing pages.

## Gaps and implementation decisions

1. **Utility strip visibility:** Kitale already had phone/email/hours and socials, but hid the entire top strip below the medium breakpoint. The support entry point was therefore absent on phones.
2. **Navigation hierarchy:** The desktop nav began only at 1280px, leaving many landscape tablets in the drawer layout. Dropdowns were plain link lists and did not visually identify their group.
3. **Mobile drawer density:** Child links were always expanded, making the drawer long; its header used text instead of the site logo.
4. **Primary action:** The Apply action disappeared on very small screens, even though it is the highest-value public action.
5. **Footer hierarchy:** The prior footer repeated company/support links in separate columns, used static company paths, and gave newsletter signup and contact details less visual weight than a grouped link list.
6. **Width requirement:** `max-w-site` is already configured at **1440px**. `container-site` applies that cap to the shared public shell. `container-content` and prose widths intentionally remain narrower for readable long-form copy; they do not narrow the full-bleed page background, header, or footer.
7. **Reference-specific content:** Yehu has board/team pages, an app, downloads, and several specialized media pages. Kitale should not create empty equivalents or invent leadership, partner, employment, or digital-banking claims. Its About page already contains mission/vision/values; its product data and consent-managed testimonials support the two useful new public destinations.
8. **Pricing discoverability:** Product details already store monthly interest rates and active product fees, but there was no single comparison page. `/loans/pricing/` now presents only published product data and distinguishes unpublished figures from zero-cost claims.
9. **Testimonial discoverability:** The homepage only showed a few featured stories. `/testimonials/` now provides a paginated archive and excludes inactive or unconsented records.
10. **Unneeded public destinations:** CSR and campaign landing pages are removed from routes, homepage, default navigation, database-driven navigation output, and sitemap. Campaign administration data and CRUD remain intact.

## Public content completeness

- The FAQ page now includes general guidance when no CMS FAQs are published. Answers explain how to compare products, use the estimate, prepare an enquiry, handle documents and follow up without inventing eligibility rules or approval promises.
- Empty states for the product catalogue, pricing, branches, resources and CMS-managed pages explain what is unavailable and provide useful routes forward instead of leaving a bare “no results” message.
- The application review now summarizes the selected product and term unit, entered employment/business details, uploaded document names and consent choices before submission.
- Application and contact confirmation pages clarify what happens next, surface the reference number, and avoid unsupported response-time promises. The application consent step points readers to the privacy notice without making an unverified legal-compliance claim.
- Real product rates and fees, branch addresses/hours, customer stories, company-specific policies and legal terms remain dependent on maintained records or owner-approved copy. These are deliberately not fabricated to make a page look populated.

## Implementation phases

### Phase 1 — Shared 1440px page frame

- Keep all public backgrounds full bleed.
- Use the shared 1440px `container-site` for the header, footer, and page sections; keep text/prose measure constrained where that improves readability.
- **Status:** The existing Tailwind `max-w-site` is already 1440px and is used by the shared public container; retained without widening every paragraph.

### Phase 2 — Header and navigation hierarchy

- Make a compact utility strip visible at phone widths, with a direct help action; keep email, hours, and social links discoverable at larger widths and in the footer.
- Show desktop navigation from the large breakpoint; group dropdown content in clear, scroll-safe panels.
- Keep account access and a persistent Apply CTA available; shorten its label at phone widths.
- Give the mobile drawer the site logo and collapsible child groups, with focus return/trapping and close-on-resize behavior.
- **Status:** Implemented in `templates/public/base.html` and `templates/components/navbar.html`; default public navigation now points to pricing and customer stories and filters the removed CSR/campaign destinations.

### Phase 3 — Footer content and conversion actions

- Add a clear apply/calculator CTA, keep newsletter signup as a dedicated band, and organize the footer into brand, managed exploration links, plan/apply links, and contact/support information.
- Surface address, hours, phone, email, WhatsApp, and CMS-managed legal links where configured.
- **Status:** Implemented in `templates/components/footer.html`; existing palette and newsletter endpoint are retained.

### Phase 4 — All public route families

- Keep all public routes on the shared base template so the header, footer, utility strip, mobile drawer, and mobile navigation remain consistent.
- Preserve full-width page backgrounds and use 1440px as the maximum shell width; preserve narrower readable article/form content.
- **Status:** Existing public templates use the shared base and 1440px `container-site`. Added the product pricing comparison and consent-filtered testimonial archive; removed public CSR and campaign pages while retaining internal campaign CRUD and stored records.

### Phase 5 — Customer decision and trust pages

- Expose the published product rate, interest method, term, and configured active fees in one place; never present missing data as a zero-cost offer.
- Provide a full customer-story archive using only active records with confirmed consent.
- **Status:** Implemented at `/loans/pricing/` and `/testimonials/`, linked from product discovery, the homepage, default navigation, and footer.

### Phase 6 — Responsive and functional verification

- Verify menu visibility and drawer state at phone, tablet, and desktop breakpoints; preserve keyboard focus and the mobile bottom navigation where the drawer is used.
- Verify footer newsletter submission wiring, route destinations, all utility links, and no document-width overflow.
- Run focused Django rendering tests, Tailwind build, and `git diff --check`.
- **Status:** 66 focused tests across applications, contact, FAQs, blog, branches, products and CMS pages pass; the calculator suite adds 17 focused passing tests. Django system checks, Tailwind build and `git diff --check` pass. Pricing and testimonials rendered in the browser at 320px, 390px, 768px and 1440px with no horizontal overflow. The calculator has a responsive input-and-estimate layout with clear product limits and disclosures. `/campaigns/` and `/corporate-responsibility/` return 404.

# Kitale Capital Visual Design, Content and CRUD Roadmap

**Review date:** 21 December 2026
**Scope:** Public website, CMS/content operations and staff dashboard presentation.
**Status:** Audit and phased roadmap, with CMS improvements, populated local-only CRUD fixtures, and a design pass delivered across Home, About, product discovery/detail, calculator, branches, resources, FAQs, application guidance, CSR, contact, support, complaints, campaigns and CMS information pages. Yehu.org-informed shared navigation, mobile drawer, and footer refinements are also delivered. Remaining work includes the application journey, approved production content, broader accessibility/responsive verification, CMS extensions and release validation.

## Executive summary

The public site is not completely unstyled: the homepage has a branded split hero, prominent calls to action, editorial typography, subtle texture, and an established navy/emerald/gold palette. The current experience nevertheless reads as pale and under-filled beside the references. The main causes are:

1. **The local preview originally had empty CRUD lists.** After the user authorized a local-only demo seed, its isolated SQLite database now contains 8 labelled demo product categories, 5 products, 10 sample fees, 10 sample requirements, 4 branches, 5 FAQ categories, 6 FAQs, 2 articles, 2 CMS pages, 11 homepage sections, 2 navigation menus with 23 items, 1 inactive banner, 1 draft campaign, and 1 inactive testimonial placeholder. Editorial records are explicitly draft, inactive, or marked as local demo content where appropriate. This explains the original empty CRUD state without implying that production has no content.
2. **The design system has one light theme and repeats a small number of surface/card patterns.** Public sections predominantly alternate cream and white. Dark navy appears mostly as a card/CTA rather than as a deliberate full-width visual counterpoint. There is no user-selectable dark theme.
3. **Content coverage is not yet a complete editorial system.** The page templates can display some dynamic content, but the CMS does not consistently support editing the objects that supply it. Several important financial-services trust and product-detail blocks are still dependent on editorial records and verified facts.
4. **CRUD is improved but not yet a complete editorial workflow.** Edit flows now exist for FAQs, banners, testimonials, navigation items, product categories, fees, and requirements. FAQ-category/media management, preview, revision history, scheduling, complete archive/restore workflows, and claim ownership/evidence are still gaps. Customer, application, complaint, and audit records should not receive casual hard-delete actions.

**Recommendation:** Use a confident, bright public default with more visual contrast, immersive dark-navy sections, rich but purposeful product imagery, and denser product evidence. The public site now uses a 1440px desktop content maximum with full-width hero and footer surfaces. Treat dark mode as an explicit product decision, not a blanket CSS inversion. Use the labelled local demo set for visual/CRUD QA only; replace it with owner-approved information before publication and complete the remaining CMS editing workflows.

**Confirmed direction:** use a light-first public site with substantial dark sections. The inaccessible ThemeForest preview is excluded unless an accessible link or screenshots are supplied. Do not populate regulated product/legal claims without approved source material.

## Reference review and access limits

### Accrual / ThemeForest template kit

Reference supplied: [Accrual – Accounting & Finance Elementor Template Kit](https://preview.themeforest.net/item/accrual-accounting-finance-elementor-template-kit/full_screen_preview/51931367).

- Attempted to open the full-screen preview in the IDE browser and retrieve it directly. The browser returned `ERR_FAILED (-2)` and page retrieval returned HTTP 403.
- The ThemeForest item page also failed to load in the IDE browser.
- The user later supplied full-page screenshots of the **light-theme Home and About pages**, resolving the visual-reference gap for those two compositions only. The files are [Home screenshot](../design/screencapture-preview-themeforest-net-item-accrual-accounting-finance-elementor-template-kit-full-screen-preview-51931367-2026-12-21-12_30_49.png) and [About screenshot](../design/screencapture-preview-themeforest-net-item-accrual-accounting-finance-elementor-template-kit-full-screen-preview-51931367-2026-12-21-12_31_39.png).
- The supplied images do **not** document the dark theme, all URLs/pages, responsive states, or interactive behavior. Those remain unverified; do not describe them as reviewed.

#### Supplied screenshot analysis: light theme

**Home page section sequence and visual system**

1. A narrow black marketplace strip sits above the site navigation. This is marketplace chrome, not part of the finance brand.
2. The cream navigation uses a compact logo, short menu and emphasized contact/action link.
3. A warm beige split hero pairs a large left-aligned headline (with italic teal emphasis), brief copy and two actions with a rounded finance/business photograph on the right.
4. A row of four high-contrast pastel metric cards (lime, lavender and related light surfaces) provides a visual pause. The particular figures and associated claims are not reusable.
5. An image-led company-introduction section uses an offset photo composition and concise copy.
6. A services/products grid uses repeated, clearly grouped cards.
7. A broad dark section creates a strong contrast change and presents a feature/industry message with supporting imagery.
8. A colored partner/logo strip is followed by a more detailed finance/industry content module.
9. Testimonial cards and editorial/resource cards supply social proof and further reading.
10. A saturated closing CTA and a large multi-column footer provide a clear end to the page.

**About page section sequence and visual system**

1. The shared marketplace strip and cream navigation carry over from Home.
2. A light breadcrumb/intro hero pairs the page heading with a large rounded image.
3. A pastel metric-card row repeats the Home rhythm; do not reuse its metrics without independently verified Kitale data.
4. A paired-image/company-story block provides editorial depth.
5. Value cards use compact icon/title/body groupings.
6. Contrasting dark and lime statement panels distinguish mission and vision.
7. The dark feature band and colored logo strip repeat across pages.
8. A leadership portrait grid, closing CTA and shared footer finish the page.

**Adaptation decisions**

- Reuse the useful composition and rhythm—warm framed hero, offset local imagery, varied pastel card surfaces, deliberate full-width dark sections and a strong footer—rather than copying the template's content.
- The current implementation applies that direction to Kitale Home and About using existing illustrative assets and local product/calculator/contact routes. It adds no fabricated metrics, partner logos, leadership profiles or customer quotations.
- Do not add a ratings row, performance claims, leadership roster, partner strip or numeric proof card unless an authorized owner supplies current, publishable source material and image rights.
- The user-confirmed direction remains a bright public default with substantial dark sections. These two light screenshots do not prove a dark-theme variant; do not add a site-wide theme toggle based on them.

### Umba public website

Reviewed the live homepage in the IDE browser and fetched the reachable Kenya public pages linked from navigation, footer, product hubs and prominent calls to action. The live homepage uses a dark, high-contrast visual language: near-black/navy header and hero, bright blue emphasis and CTA, colorful dashboard/phone-style product illustrations, and a distinct support bar. Cookie preferences appear as an overlay on first visit. The content model is conversion-oriented: product hubs, proof, benefits, requirements, how-to steps, repeated application links, FAQs and contact routes.

The following route inventory records the observed page structures, not an endorsement of the wording or any claim that its rates/terms apply to Kitale Capital.

| Page / URL | Observed structure and design role |
|---|---|
| [Home](https://umba.com/) | Dark header and split hero with country/licensing cue, large product promise, app-store/web-app CTAs and layered account/loan/payment interface cards. Product shortcut cards lead into lending, asset finance, savings and payments. Separate individual and business banking blocks; partner logo strip, high-level scale metrics, FAQ, three-step application flow and final support/application links. Stronger visual density and concrete entry points than Kitale’s current preview. |
| [Personal banking](https://umba.com/kenya/personal) | Persona hub: high-yield savings and loans proposition; app downloads; compact product tiles with value statements and bullets; trust/licence callout; application steps and contact routes. |
| [Business banking](https://umba.com/kenya/business) | Business-specific hero image and statement, then grouped account/payment products and financing/API options. Trust proof and application/support steps close the page. |
| [Loans hub](https://umba.com/kenya/loans) | Loans/asset-financing hero, loan families grouped by customer goal, feature bullets per product, cross-links to personal/business/help, regulatory trust block and application steps. |
| [Logbook loan](https://umba.com/kenya/logbook-loan) | Product detail with product title, benefits badges, interactive repayment calculator, rate/range/term inputs and repayment result. Continues with eligibility/document checklist, process explanation, repeated apply CTAs, FAQ and support contact. |
| [Car finance](https://umba.com/kenya/car-finance) | Product-specific hero and calculator, finance range/term, relevant qualification documents, apply CTAs, process, FAQs and support. Similar template to logbook but with purchase-specific requirements and explanation. |
| [Savings](https://umba.com/kenya/savings-ke) | Savings proposition and regulatory proof, two savings modes (flexible and fixed), separate visuals, eligibility/documents, FAQs, support and app CTAs. |
| [Fixed deposit](https://umba.com/kenya/apply/fixed-deposit) | Short application/product explainer: headline rate, term/minimum/deposit-insurance fact list, requirements, three onboarding steps, app-download CTA. |
| [UmbaPay](https://umba.com/kenya/umbapay) | Brand/product hero, mobile imagery, business benefits grouped into account, credit and savings, app CTAs, FAQ and get-started CTA. |
| [Business account](https://umba.com/kenya/umba-business-bank-account) | Account-first hero, lifestyle image, feature blocks (fee, payroll, vendor payments), sales/contact CTA. Useful structure, though the fetched page has generic or dated copy that should not be copied. |
| [Bulk payments](https://umba.com/kenya/bulk-payment) | Product/dashboard image, trusted-company logos, payment feature cards (account, saved recipients, reports), sign-up CTA. |
| [International VAN](https://umba.com/kenya/international-van) | Large international-payment promise, availability/fee/support stat row, account state cards, benefit grid, three-step flow and app CTA. |
| [Trade finance](https://umba.com/kenya/trade-finance) | B2B contract/tender framing, product instrument cards, short process, SME/trust benefits and contact route. |
| [Partner API](https://umba.com/kenya/partner-api) | Technical B2B page with capability catalogue, approvals and onboarding sequence, developer-oriented sandbox content, API FAQs and trust section. |
| [Trade Finance API](https://umba.com/kenya/trade-finance-api) | Developer/product page with capability/value cards, workflow diagram, sample API request, security details, sandbox-to-production flow and technical FAQs. |
| [About Umba](https://umba.com/kenya/about-us-ke) | Company mission/vision, progress metrics, offering groups, team imagery and illustrated core-value grid. The fetched copy contains duplicated value entries; this is a reminder to pair content density with QA. |
| [Leadership](https://umba.com/kenya/our-leadership-ke) | Individual portrait/name/title profiles, professional links, investor/backer logo strip and contact details. Trust depends on current, approved profiles and image rights. |
| [Careers](https://umba.com/kenya/careers) | Hiring hero, live role list/cards linking to an external applicant-tracking service, contact/help footer. |
| [Press](https://umba.com/kenya/press-page) | Featured video/coverage and dated press cards linking to third-party reporting, followed by short and boilerplate company descriptions and press contact. |
| [Contact](https://umba.com/kenya/contact-us) | Contact headline and direct email/call/location cards, business hours, map route and immediate support CTA. |
| [Help and FAQs](https://umba.com/kenya/help) | Search-like section anchors, contact shortcuts, grouped product FAQ sections and detailed documentation guides; repeated help/support CTA. |
| [Transparency / Privacy](https://umba.com/kenya/transparency) | Long-form legal content with document hierarchy, headings, numbered clauses, definitions and version metadata. |
| [Terms](https://umba.com/kenya/transparency?tab=tab-terms) | Long-form terms presented in the same transparency/legal area, with applicability and definitions clearly structured. |
| [Cookies policy](https://umba.com/cookies) | Cookie purpose, consent and withdrawal explanation; categorized cookie tables and user-rights information. The homepage also presents consent controls. |
| [Nigeria country route](https://umba.com/nigeria) | Separate market-specific lending landing page. It is not a suitable source for Kenyan financial claims; country selection is visible in the global site. |

Other journeys in the navigation leave the brochure site for sign-in, application, partner sandbox, third-party recruiting or external app stores. Those authenticated/external flows were not treated as public brochure page templates.

### Yehu Impact public website

Reviewed [yehu.org](https://yehu.org/) in the browser, including its global navigation, sitemap route families, representative pages and product detail, and mobile/desktop layout behavior. This is a structure and usability reference only: **do not copy Yehu's colors, wording, images, brand assets, or financial claims.** Kitale's existing navy, emerald, gold, coral and blue tokens remain the source of truth.

**Global shell:** The header leads with contact/utility information and groups the broader site into company, products/services, resources and contact paths. Desktop navigation exposes nested choices; mobile replaces it with a hamburger and a vertically navigable menu. The footer is a dense, multi-column destination index with contact and office details. Kitale has adapted the structural ideas through its own About, Financing, Resources, Branches and Support groups, and a regrouped footer; it does not reuse Yehu's labels or visual identity.

**Page families and observed content flow:** the site presents company pages (About, mission/vision/values, testimonials, board/management and partners); service and product pages (loan products, category archive, individual product details, mobile banking and capacity building); pricing and calculator information; editorial/news, CSR and gallery content; and contact, careers, downloads, FAQ and other utility routes. Representative pages showed a story/history and service-value layout on About, a mission/vision/values sequence, a category archive with WordPress-style sidebar modules, loan pricing grouped by product family, and a product detail with benefit statement and application form. Contact combines head-office details, business hours, office locations and an enquiry form. Homepage and product pages use repeated contact/apply prompts to keep the conversion route visible.

| Inspected Yehu route | Observed structure |
|---|---|
| [About Us](https://yehu.org/about-us/) | Company history, achievements, summary, customer value proposition and differentiators. |
| [Mission, Vision and Core Values](https://yehu.org/mission-vision-and-core-values/) | Mission, vision, values, community/service charter and closing CTA. |
| [Capacity Building](https://yehu.org/capacity-building/) | Community-focused introduction and contact/enquiry prompt. |
| [Loan Pricing](https://yehu.org/loan-pricing/) | Pricing grouped by financial product families. |
| [Loan Products](https://yehu.org/loan-products/) | The rendered route exposed only its page heading during this review; deeper content could not be verified. |
| [Loan Products category archive](https://yehu.org/yehu-products-category/loan-products/) | Archive-style title with recent-post, archive, category and popular-tag side modules. |
| [Asset Loan](https://yehu.org/yehu-products/asset-loan/) | Product promise/benefits followed by an application form. |
| [Contact Us](https://yehu.org/contact-us/) | Head-office contact, working hours, enquiry form and office locations. |

**Responsive and quality notes:** the inspected public routes rendered without document-width overflow at a 1440px viewport; the earlier mobile check also found no horizontal overflow at 390px. The mobile utility/header content wraps and the site provides a hamburger menu. Content density and section composition vary by route. At least one public loan-products route exposed only its heading in the fetched/rendered content, and some dynamic profile/utility endpoints returned only the shared contact shell through the available text-fetch path. This is an evidence limitation, not proof those pages are intentionally empty. The page inventory and route families were reviewed, but deep visual review was not possible for every dynamic profile, archive, and individual product route.

**Kitale adaptation:** use the header's clearer grouping, compact contact affordance, destination-rich footer, and long-page narrative as structural inspiration. Keep Kitale's existing responsive 1440px desktop content cap and full-bleed hero/footer surfaces. Improve each page with meaningful product/story modules and CMS-managed approved details, while preserving Kitale colors, original/licensed assets, its own copy, and its own conversion actions.

### Patterns worth adapting, not copying

- **A high-contrast first fold:** dark or saturated hero field, strong headline, one clear primary action, and a visible product/UI/image story.
- **Goal-based segmentation:** people can choose a product family quickly; business and individual needs are not mixed into one indistinct catalogue.
- **Product evidence beside action:** ranges, terms, requirements, fees/rates and calculator are discoverable before application.
- **Long-page narrative:** alternate hero, product/benefit modules, proof, process, FAQ and final CTA so a page is informative without becoming one long text slab.
- **Rich imagery and product UI illustrations:** show the service in context instead of repeating generic stock photography. Use original/licensed local images and accurate alt text.
- **Trust in the page flow:** regulator/deposit protection claims, contact availability, product disclosures and press/partner proof are visible near decisions—but Kitale must publish only verified claims.
- **Strong information hierarchy:** small eyebrow, oversized headline, short explanatory copy, clear module title, visual evidence, CTA, and useful whitespace.
- **Operational warning:** the reference's content is not flawless. Duplicated values, generic wording and changing claims show why publishing previews, scheduled expiry and editorial validation are part of the design system.
- **Navigation and footer clarity:** group destinations around user goals and put useful contact and page links in a predictable full-width footer, without reproducing another site's brand treatment.

## Kitale Capital: evidence and design audit

### Evidence boundaries

- The current local website runs at [http://127.0.0.1:8020/](http://127.0.0.1:8020/), backed by the isolated SQLite file `/tmp/kitale-capital-runserver-20261221.sqlite3`.
- The user authorized a local-only demo seed. The isolated database contains 8 product categories, 5 products, 10 sample fees, 10 sample requirements, 4 branches, 5 FAQ categories and 6 FAQs.
- It also contains 2 article records (one published generic local-demo checklist and one draft), 2 CMS pages (a draft and a published local-only privacy-notice placeholder), 11 homepage sections, 2 navigation menus with 23 items, 1 inactive banner, 1 draft campaign, and 1 inactive/no-consent testimonial placeholder.
- `scripts/seed_data.py` now requires an explicit opt-in, `DEBUG=True`, and SQLite. Its records are visibly labelled demo content, and the public preview displays a warning. Never copy those records into production or represent them as approved information.
- The local preview database is isolated; its contents do not establish whether the production database has records.
- The homepage now uses the seeded catalogue content for visual QA instead of an empty featured-products area. Its desktop content maximum is 1440px, with full-width hero and footer surfaces.

### Shared visual system

**What exists:** Inter/Manrope typography; navy, emerald, gold, coral and blue tokens; pale cream/canvas background; white surfaces; shadows, rounded cards, subtle dot/radial hero texture; reduced-motion behavior; one DaisyUI `kitalecapital` theme.

**Why it can still feel plain:**

- Most public sections use the same light background, card, border, rounded corner and shadow treatment. The design has components, but insufficient variation in page rhythm and art direction.
- The palette's green/gold accents are used as small labels, rules and buttons rather than as large, intentional color fields. Navy panels do exist, but are generally side cards/CTAs.
- Many modules are text-and-card grids. Large visual anchors, purposeful illustrations, photography variety, data visualization and editorial storytelling are limited or record-dependent.
- Product imagery falls back to a small set of repeated generic photos or a generic money icon. Repetition weakens the catalogue and can make distinct products look interchangeable.
- `data-theme="kitalecapital"` is hard-coded across public and dashboard shells; `tailwind.config.js` declares only one DaisyUI theme and has `darkTheme: false`. There is no actual light/dark preference or dark token system.
- Shared page components give consistency, but pages sometimes reuse the same hero, eyebrow, card and CTA formula even when their information architecture differs.
- The typography scale and whitespace are generally readable; the problem is not simply “too much whitespace.” Empty dynamic regions, samey surfaces, weak visual evidence and limited story are the greater issues.

### Page-by-page public site review and improvement direction

| Kitale page/template | Current structure / observed issue | Recommended design and content upgrade |
|---|---|---|
| Home — `templates/public/home/index.html` | Split hero with application/product CTAs, checklist-style assurances and illustrative image; conditional banner and featured-product records; about, benefits, process, calculator, FAQ, testimonial/resource and final CTA sections. In the isolated preview, the featured-product heading appears with no cards because there are no product records. Several sections can similarly collapse when content is absent. | Keep one clear product action and calculator alternative, but add an editorial art direction (large locally licensed photo or original product UI illustration), approved proof/stat strip, goal-led product categories, a useful comparison teaser, customer journey, verified testimonials, financial-literacy feature and a strong dark-navy/emerald CTA band. If a data-driven section has zero records, hide the full module or show an editorially intentional fallback; do not leave a heading and empty expanse. Seed realistic non-production content for review. |
| Product catalogue — `templates/public/products/list.html` | Search, category and customer filters, result count, product cards, amount range, pagination and no-results state. Present design is a standard card grid; product records/images are database-dependent. | Lead with product families or customer goals, then support filters. Cards should summarize audience, verified range/term, rate method and next step; surface “compare” only if a sound comparison model exists. Use distinct, licensed image/icon art by product category. Add result-state illustration, sort only if ordering is governed, and make all financial values come from approved product data. |
| Product detail — `templates/public/products/detail.html` | Product hero, apply/calculator CTA, five-fact bar, description/benefits/eligibility/requirements and FAQ. Strong foundation, but repeating the catalogue's generic photography and text-card stack reduces distinction. | Build a product-specific page narrative: who it is for; amount/term/rate/method; fee breakdown; realistic example and total cost; eligibility and document checklist; process/timing; calculator or enquiry; FAQs; support. Add an anchored section nav for long content and visually distinguish required facts from marketing copy. Only publish validated fees/rates and approved repayment examples. |
| Calculator — `templates/public/calculators/calculator.html` | Product/amount/month inputs, result area, progressive POST/HTMX path and disclaimer. Empty state currently looks like a blank result panel. | Make the result panel immediately useful with a labeled illustration/sample prompt, then show monthly installment, total paid, interest, fees (upfront vs financed), schedule/method explanation, and a disclosure. Where possible show a small payment breakdown chart/table. Keep server-side calculation authoritative and explain estimate vs offer. Avoid unsupported products/terms. |
| About — `templates/public/pages/about.html` | CMS page fields conditionally replace a built-in fallback; hero and generic local illustrative photo, purpose/mission/vision/value modules and CTA. | Publish a concise, factual timeline, leadership/branch presence, governance, service model and meaningful local imagery. Make each proof point attributable and maintainable through CMS rather than adding invented metrics or claims. |
| CSR — `templates/public/pages/csr.html` | Generic impact hero and four static focus cards, with news updates only when articles exist. Some current text describes commitments as if proven. | Keep only initiatives with evidence: program, place, date, partner, measurable result and photo consent. Build impact stories/case cards and dated updates. Until evidence is approved, use clearly stated intentions rather than completed-impact claims. |
| How to apply — `templates/public/pages/how_to_apply.html` | Six textual steps, sidebar reminders, product links conditionally shown. | Create a visual stepper/timeline with distinct expectations, documents by product, realistic contact/follow-up timing, privacy and escalation links, and an explicit application-vs-approval distinction. |
| Branch listing/detail — `templates/public/branches/list.html`, `templates/public/branches/detail.html` | Search/county filter, branch cards with contact/map actions; detail has hours/address/contact/map and an enquiry CTA. Empty branch data results in a thin catalogue. | Show a map/list toggle only if geodata and operations are maintained; add branch photos, opening/holiday status, accessibility/contact methods and directions. Ensure closures and branch hours have a CMS owner and last-verified date. |
| Financial resources — `templates/public/blog/list.html`, `templates/public/blog/detail.html` | Featured guide, category links, card grid; article body plus related resources and product CTA. With no articles, the page has only an empty-state block. | Establish editorial coverage and templates: borrowing basics, total-cost examples, document checklists, budgeting, fraud safety and business cash flow. Add reading time, publication/review dates and named reviewer where appropriate. Product links should be contextually relevant and reviewed. |
| FAQs — `templates/public/faqs/list.html` | Server-rendered category accordions with GET/HTMX search and contact/branch CTA. Content depends on categories and FAQs. | Populate grouped questions by product, eligibility, fees, application status, privacy, complaints and branch support. Make unanswered searches useful with contact escalation and suggested topics. Add review date/owner to admin records. |
| Contact — `templates/public/contact/contact.html` | Contact form and support detail/sidebar; useful validation, privacy notice and branch selection. | Strengthen with verified business hours, response expectations only if service-backed, alternate support choices, branch shortcut, safe contact consent and reassurance about what happens after submit. Do not show demo contact details. |
| Customer support — `templates/public/support/support.html` | Support form, request-type guide, complaint route and optional phone card. | Add a clear “general question / application / repayment / account safety” routing guide, accessibility to urgent support contacts, and tracked submission confirmation. Keep no fabricated response SLAs. |
| Formal complaint — `templates/public/support/complaint.html` | Complaint form, reference/tracking explanation, and support alternative. | Add a factual escalation path, expected stages, reference use, policy links, secure-data guidance and accessible status follow-up. Timelines and regulator escalation must be approved by compliance. |
| Campaigns — `templates/public/marketing/campaigns.html` | Campaign cards or a no-current-campaign empty state; visible period and CTA. | Give every live campaign expiry, approved terms/disclosure, product relation, responsible owner and a preview. On expiry, remove it from public listings automatically and keep its audit record. Never use a banner for a financial claim without a review trail. |
| Public application wizard — `templates/public/applications/step*.html`, review and confirmation | Multi-step flow, progress, server-side forms, review and acknowledgement. It is task-oriented and noindex. | Preserve the focused form shell but add selected-product context, step summary, clear save/resume behavior only if implemented securely, document checklist before upload, progress recovery, field-level error focus and final review of fees/amount/term. Never show an approval promise. |
| CMS-managed pages / policy URLs — `templates/public/pages/page.html` and page model | General CMS page layout plus footer links to legal pages. The isolated preview contains no policy CMS records; earlier preview smoke checks returned 404 for privacy, terms, cookies and credit-disclosure. Production status is unverified. | Verify each policy URL in production and publish approved legal text. Add a content completeness/expiry check before launch. Do not invent legal copy or assume that a footer link means a policy exists. |
| Contact/support success, application confirmation/review, unsubscribe pages | Transaction/result pages use noindex and are not primary brand pages. | Keep minimal and focused, but use a clear success state, reference/next steps, safe follow-up links and appropriate privacy information. |

### Page-by-page implementation sequence

Update one route group at a time so its content model, design, responsive behavior and empty states can be reviewed before moving on. For each page, retain the established brand palette while giving its information architecture a distinct composition. Do not create metrics, testimonials, eligibility guarantees, response timelines, branch facts or legal terms without approved source material.

| Sequence | Page or route group | Page-specific implementation and acceptance checks | Status |
|---|---|---|---|
| 1 | Homepage — `/` | Hero, goal-led navigation, current published products, fact-backed amount/term/interest summaries, learning and support paths; handle missing product, campaign, branch, FAQ and article records intentionally. Verify desktop and phone layouts and record-backed card content. | First refinement delivered: dynamic product spotlight and product fact summaries. Desktop and 390px mobile visual checks passed with isolated sample data; broader route/content QA remains. |
| 2 | About — `/about/` | Present approved CMS story when published; preserve an intentional fallback when absent; connect the story to published product information, planning tools and support without adding unverified metrics or leadership claims. | CMS-story layout, empty-body recovery and practical next-step paths delivered. 10 core public-page tests passed; desktop and 390px mobile visual checks passed with isolated sample content. Approved company copy and image rights remain owner sign-off items. |
| 3 | Product catalogue — `/loans/` | Clarify goal/category discovery, searchable filters, result counts, fact-backed product summaries and distinct empty/no-match states; ensure each card opens correct details. | Catalogue refinement delivered: cards show record-backed range, term, interest method and customer type; empty categories are removed from the filter and shared navigation. Product listing tests passed; desktop and 390px mobile visual checks passed with isolated sample data. |
| 4 | Product detail — `/loans/<product-slug>/` | Organize who it may suit, published terms/fees, eligibility, requirements, process, calculator, FAQs and application actions; validate all displayed values against the product record. | Product-detail refinement delivered: suppresses zero/invalid amount and rate claims, only renders a monthly estimate when its range is valid, recovers textual requirements when structured rows are absent, and clarifies itemized fee presentation. Focused detail/pricing tests passed; desktop and 390px mobile visual checks passed with isolated sample data. |
| 5 | Calculator — `/loan-calculator/` | Explain inputs, calculation method, assumptions, fees and estimate limitations; handle ineligible/no-product states and server validation errors. | Calculator result refinement delivered: displays the first and final scheduled instalment split into principal, interest, and included fees, while keeping upfront fees separate. Focused HTMX/standard-POST tests passed; desktop and 390px mobile result previews passed without horizontal overflow. |
| 6 | Application journey — `/apply/`, `/apply/step/*`, `/apply/review/`, `/apply/received/<reference>/` | Refine one step at a time: selected-product context, document expectations, accessible field errors, review, confirmation/reference and safe session behavior. Test transitions, invalid inputs and refresh/back behavior. | Step 1 refinement delivered: product choices show their published KES range and term unit, amount/term fields explain valid bounds, and the side panel previews the enquiry stages without implying approval. Focused form/progress tests and desktop/mobile visual checks passed. Steps 2–6 still need page-specific refinement and end-to-end review. |
| 7 | Branches — `/branches/`, `/branches/<branch-slug>/` | Improve directory discovery and detail hierarchy; only expose operational hours, location and contact data from maintained branch records; give empty and filter states a next action. | Existing design pass; queued. |
| 8 | Resources and FAQs — `/resources/`, `/resources/<article-slug>/`, `/faqs/` | Provide editorial hierarchy, review dates when supported, accessible reading/search patterns, related links and useful no-content/no-match states. Editorial facts require approved source material. | Existing design pass; queued. |
| 9 | How to apply and CSR — `/how-to-apply/`, `/corporate-responsibility/` | Clarify verified process and expectations; distinguish future commitments from completed impact; omit unsupported timing, impact, partner and outcome claims. | Existing design pass; queued. |
| 10 | Contact, support and complaints — `/contact/`, `/support/`, `/support/complaint/` | Distinguish enquiry types, preserve field-level accessibility and privacy notices, explain confirmation/reference use and escalation without promising unapproved response times. | Existing design pass; queued for route-level QA. |
| 11 | Campaigns and CMS policy pages — `/campaigns/`, `/privacy-policy/`, `/terms-and-conditions/`, `/cookie-policy/`, `/credit-disclosure/` | Present only active reviewed campaigns with dates and approved terms; verify every legal page exists and uses owner-approved current copy before launch. | Campaign presentation pass delivered; legal page content and live URL checks blocked on authorized copy. |
| 12 | Shared shell and transaction states | Check navigation, footer, newsletter feedback, success/confirmation pages, metadata, keyboard use and 320–1920 CSS px across representative routes. | Cross-route verification remains. |

**Per-page sign-off checklist:** (1) record which facts are CMS/product/branch-backed and who approves them; (2) define the page hierarchy and a useful no-data state; (3) ensure all links and forms work; (4) verify metadata and accessible labels/heading order; (5) check narrow and wide layouts; (6) add focused regression tests; (7) record any unresolved source-content or policy dependency before marking the route complete.

### CMS and dashboard presentation

**CMS:** The CMS already has a dark/navy sidebar, light content canvas, KPI cards, recent-page/article lists and homepage preview link. Its content forms and lists are mostly utilitarian, and the isolated DB naturally renders “No pages/articles/banners yet.” A visual refresh should focus on a useful content workspace: “needs review,” scheduled/expired, recently edited, missing metadata/media, quick-create actions, and live preview rather than adding decorative charts without editorial value.

**Administration dashboard:** The dashboard uses five KPI cards, application status/product bars, seven-day trend, recent applications and quick links. The analytics are text/bar-based, and empty data yields repeated “No data” messages. Improve hierarchy and useful queue/workload summaries, not cosmetic chart count. Use clear role-aware actions, visible branch scope, actionable zero states, and a responsive application queue.

**Shared staff design:** CMS and administration both use the same single light theme tokens with dark sidebars. This is already a useful contrast pattern. Add a richer, brand-consistent hierarchy and avoid forcing public-site decorative modules into data-heavy operational tables. The customer portal is another shell and should receive a distinct task-focused review before a shared dashboard theme is imposed.

## CRUD and content operations inventory

This table describes the routes and handlers inspected in `apps/cms_app/views.py`, `apps/accounts/admin_views.py`, and `apps/marketing/admin_views.py`. It distinguishes intentional lifecycle control from missing in-place editing.

| Content/entity | Current capability observed | Gap / recommendation |
|---|---|---|
| CMS pages | List/search/status; create/edit; draft → review → publish, unpublish and return for revision. | No page delete/archive action is exposed in CMS routes. Add a safe archive/restore workflow, slug/redirect checks, dependency warnings and audit history. Preserve pages needed for policy/audit history. |
| Articles/news | List/status; create/edit; submit/review/publish/unpublish/archive transitions. | Archive exists, which is preferable to casual deletion. Add an explicit restore/unarchive path if required; add revision history, preview, publication scheduling and review/metadata completeness indicators. |
| Homepage sections | Existing predefined rows can edit heading/subheading/body/CTA and toggle visibility. | Section inventory is hard-coded to a fixed set of keys; no content blocks/media/reorder CRUD through CMS. Build validated block types (hero, feature grid, proof, process, testimonials, resource, CTA), preview and safe reordering rather than arbitrary HTML. |
| Navigation menus/items | Create/toggle menus; add, move, enable/disable and delete items. | Navigation items now have a validated edit form for label, URL, parent, order, CSS class and visibility. Menu update/delete remains absent; drag/reorder, preview and deletion safeguards remain future work. |
| URL redirects | Create, enable/disable, delete; validation for paths and destinations. | Core CRUD exists. Add loop/chain detection, hit/last-used analytics, bulk import with preview and retention/audit. |
| Banners | Create, enable/disable, delete; images/CTA supplied at creation. | Banners now have an edit form for copy, CTA, media, ordering and schedule with safe-link/date validation. Preview, image focal/alt metadata and automated expiry remain future work. |
| FAQs | Create, publish/unpublish, feature, delete. | FAQs now have an edit form for question, answer, category, related product and display order; publication state is preserved. FAQ-category CRUD, preview, owner/review date and archival remain future work. |
| Testimonials | Create, record/revoke consent, enable/disable, delete. Consent is required before publication. | Testimonials now have an edit form for identity, quote, media, product and order. Changing identity, quote, image or product clears consent and unpublishes the record pending renewed authorization. Evidence reference/history and soft archive remain future work. |
| Newsletter subscribers | Search, export, suppress/unsubscribe; broadcast preview then queue. | Suppression is preferable to delete for consent/audit. Add suppression reason/source, consent timestamp/provenance, retention/export controls, broadcast history and failure reporting. Do not make unsubscribe reversible without fresh consent. |
| Products | List/create/edit; lifecycle and approval checks; fee and requirement creation; fee deletion. | Staff can now create/edit/archive product categories, and create/edit/remove product fees and requirements. Changes to a published product's fees/requirements require publishing permission; product/category hard deletion remains intentionally unavailable. Versioned approval history, preview and restore remain future work. |
| Branches | List/search/create/edit and operating-hours management; branch-scoped roles. | No explicit delete route. Use deactivation/closure/archive with effective date, redirect/map/contact verification and active applications warning; add branch preview and last-verified date. |
| Marketing campaigns | List/status; create/edit; independent review/approval and automatic expiry helper. | No delete route. Use cancelled/archived with reason and record; add scheduled preview and explicit expired/approved states. Preserve approval and date history. |
| Staff users | List/create/edit with role/branch controls. | No delete route; use deactivate/revoke sessions/role changes with audit. Add access review, last login and 2FA status rather than deleting identity history. |
| Customer records, applications, tickets, complaints, tasks, audit | Read/detail and workflow/status actions, not general CRUD. | These are operational/financial records, not marketing copy. Do not add unrestricted hard delete. Add retention/legal-hold policy, correction workflow, controlled anonymization where lawful, and audit logs. |
| Product categories, article categories/tags, media assets | Models are referenced by content but not all have first-class CMS CRUD. | Add managed taxonomy with merge/redirect safeguards, usage counts, archive rather than destructive delete, and media library with usage, rights, alt text, focal point and replacement warnings. |

### Editorial content model to support the redesign

Every public-facing record should have a content owner, status, last-reviewed date, and a preview. Use structured fields rather than one large unvalidated paragraph wherever layout or product claims need consistency.

- **Product:** audience/use case; summary; amounts and term/unit; interest method/rate source; all fees and timing; example assumptions; eligibility; document requirements; security/collateral if applicable; application steps; FAQs; approved disclosure; image rights/alt; effective date; status; reviewer; SEO.
- **Branch:** public name, active/closed state and effective date; address/map/coordinates; phone/email; hours and holiday notes; accessibility notes; image permission/alt; last verification.
- **Article:** topic/category, title, standfirst, body with semantic blocks, author/reviewer, reading time, publish/review dates, related products/FAQs, media rights/alt, metadata, status.
- **FAQ:** category, question, answer, related products/pages, display order, publish status, owner, last-reviewed date.
- **Campaign/banner:** audience/product, headline, body, CTA, approved terms/disclosure, media variants/focal points, scheduled start/end, reviewer, state and expiry handling.
- **Trust/impact proof:** claim, supporting source/evidence, owner, approval date, review/expiry date, public wording and permitted media. No metrics, licenses, awards, customer stories or assurances without proof.
- **Legal content:** policy type, approved document/version, effective date, review date, approver, current/retired state and controlled public URL. Use counsel/compliance-approved copy.

## Prioritized implementation phases

The first implementation slice is complete; the remaining work is staged below.

### Phase 0 — Confirm the reference and establish a truthful baseline

- Obtain an accessible ThemeForest demo or screenshots/page inventory for the blocked reference.
- **Complete:** confirmed a light-first site with dark sections; the inaccessible ThemeForest preview is excluded for now. Reviewed Yehu's sitemap/page families and representative layouts; the limits of dynamic-page inspection are documented above.
- Inventory production public content and approved product/legal sources; compare them with the isolated local preview without copying production data into development.
- **Complete for the local preview:** establish clearly labelled, guarded, idempotent demo fixtures and seeded CMS section records. Provide an explicit command to opt into seeding; never use these fixtures as production copy.
- Capture baseline screenshots for all local routes at desktop, tablet and phone sizes; record empty/dynamic state behavior.

**Exit:** visual direction and safe local demo-data boundaries are documented. ThemeForest access remains unavailable; production content approval and complete per-route screenshot baselines remain outstanding.

### Phase 1 — Brand visual system and reusable page composition

- **Initial slice complete:** homepage now links to live product categories, uses published products when no featured records are selected, and presents an intentional dark CTA state when no products are published.
- Remaining: define any additional semantic tokens and reusable content modules; add original/licensed local imagery and route-specific composition.
- Introduce planned color rhythm: light reading surfaces, full-width deep navy/emerald feature sections, bright accent CTAs, controlled gradients and meaningful visual anchoring.
- Refine typography hierarchy, section spacing, image aspect/focal conventions, button and card variants, breadcrumb, trust/proof strip, editorial feature and comparison table.
- Keep accessible contrast, visible focus, reduced motion and forced-colors behavior in the token contract.
- Use original or licensed Kenya-relevant imagery and product UI illustration; remove repetitious generic fallback art where possible.

**Progress:** site content containers cap at 1440px; shared public hero panels bleed to the page edges with responsive internal padding; the homepage hero has a full-width gradient; and the footer is a full-width dark navy surface. The shared header now has grouped destination menus and a mobile drawer outside the sticky header, fixing its prior 72px clipping/containing-block issue. The drawer is scrollable, locks background scrolling and receives initial focus; footer links are grouped and unconfigured legal links are not rendered. Targeted responsive checks at 390, 768, 1024, 1440 and 1920px found no horizontal overflow. Existing route-specific typography, imagery, feature sections and CTA patterns remain in place.

**Exit:** still open. Remaining routes, responsive visual review, accessibility/contrast verification and any approved dark-theme variant have not been completed.

### Phase 2 — Content records and CMS authoring completeness

- **Initial slice complete:** edit workflows added for FAQs, banners, testimonials and navigation items; category and nested fee/requirement create/edit/archive/remove workflows were added. Key consent and published-term authorization checks have regression coverage. The local-only preview now has labelled content in catalogue and editorial CRUD lists, including intentionally draft/inactive examples for unfinished content.
- Add safe archive/restore rather than indiscriminate hard deletion; add page/article lifecycle restore where product policy requires it.
- Remaining: FAQ-category and media-library management, schedule/expiry automation, page preview, revision history, completeness checks and broader change audit.
- Add required owner/review/claim-evidence fields and preview-safe validation for rates, costs, privacy/legal records and consent.
- Populate approved copy and assets record-by-record; create a content checklist and acceptance sign-off per route.

**Exit:** partially met. Editors can now edit the named content types; preview, review/approval extensions, complete archive/restore and claim ownership/evidence are still outstanding.

### Phase 3 — Public homepage and catalogue redesign

- **Initial design slice delivered:** Home now has a warm framed hero, four working product/calculator/branch/contact shortcuts, image-led company introduction, rounded dark-teal calculator feature and a high-contrast closing CTA. About uses the same shell and a fact-preserving story/value layout. Product listing/detail now share the framed hero; listing also exposes category shortcuts and truthful zero-result messaging.
- **Homepage refinement delivered:** the hero can spotlight a published product and product cards surface record-backed amount range, repayment term and interest method, with a clear prompt to review full fees and requirements before applying. Desktop/mobile visual checks were performed using isolated preview content.
- **Product catalogue refinement delivered:** the page now explains the comparison facts, indicates the result count, highlights the active category, and shows record-backed range, term, customer type and interest method. Shared category navigation no longer links to categories without published products.
- Continue redesigning home around product choice, verified trust, how it works, customer stories only with consent and useful financial education.
- Add product-category/goal landing groupings and a visually informative comparison path.
- Build card content density around approved range, term, audience, rate method and fees; provide category-specific art.
- Empty states must look intentional, retain useful navigation and never leave orphaned headings or blank featured slots.

**Exit:** still open. The home and catalogue must remain compelling with both seeded content and legitimate no-results states; visitors can reach product details/calculator/application in a short, measurable path.

### Phase 4 — Product details, calculator and application journey

- Product detail already exposes facts, fees, requirements, process, FAQ and contact; the visual shell now matches the refreshed light-first system.
- **Calculator presentation slice delivered:** a structured intro panel, clearer empty result preview and a dark result surface. When no eligible monthly product exists, the page gives product/contact actions instead of an unusable form; server validation errors remain visible.
- Continue improving calculator result explanation and ensure calculation assumptions match approved product records.
- Carry product context through the application; communicate documents, saved progress (if designed safely), errors, next steps and reference number.
- Content owners/compliance approve all numeric and eligibility material.

**Exit:** sample products pass product-record-to-public-page-to-calculator-to-application consistency tests; no implied approval or unsupported financial promise.

### Phase 5 — Remaining public route art direction

- **Branch slice delivered:** listing/detail use the shared framed hero; the directory has a contact path when branch data is absent and distinguishes a zero-data state from a filtered no-match state.
- **Information-route slice delivered:** resources, article detail, FAQs, how-to-apply, CSR and contact now use the shared warm hero treatment. FAQ search with no results and an empty FAQ catalogue show an explicit recovery/contact path.
- **Support, complaints and campaigns slice delivered:** these routes use the shared framed hero, clear form entry points and tailored campaign cards with accessible offer dates; the campaign empty state links to products and FAQs.
- **CMS information pages delivered:** published pages use the shared warm hero, readable article surface and a contact recovery state when no body content is present.
- **About page refinement delivered:** a published company story now sits alongside clear product, calculator and support paths; a published page with an empty body gets an intentional recovery panel instead of a content gap.
- Continue with remaining route-specific checklists, verified proof and approved imagery. Legal copy and publication dates still require authorized content owners. The supplied reference images cover only selected light-theme screens, so they do not establish a dark-theme variant.
- Populate editorial guides and FAQ answers only from approved sources; establish publication/review/expiry ownership.
- Complete policy-page publication and live URL checks with authorized legal content.

**Exit:** every public route has a completed content/design checklist, working links, correct metadata and a useful no-data state.

### Phase 6 — CMS and staff dashboard polish

- Create editorial overview queues (draft, review, scheduled, expired, missing metadata, missing media/consent) and role-aware quick actions.
- Rework the operations dashboard around actionable queues, branch scope, customer care and application workflows; add charts only where they help a concrete decision.
- Add a content preview/publish audit trail and mobile-friendly, accessible list/filter/form patterns.
- Keep public marketing pages, CMS and operations dashboards visually related but appropriately distinct.

**Exit:** role-based staff tasks can be completed without raw database access; sensitive records remain protected and audited.

### Phase 7 — Verification, rollout and governance

- Test every route and CMS CRUD transition with permissions and representative data.
- Validate 320–1920 CSS px, keyboard, 200% zoom, screen reader, reduced motion, forced colors and selected light/dark mode.
- Verify public/production `SITE_URL`, legal URLs, campaign expiry, social metadata, image rights, rate/configuration consistency and backups.
- Measure production-like LCP/CLS/INP and page weight before changing third-party scripts or adding animation.
- Release in reversible increments with migration/data-backup plans and staff-editor training.

**Exit:** no known critical design/accessibility/content blockers; content owners and operators have a documented release and review routine.

## Acceptance criteria

- No blank section caused by a missing record; meaningful zero states provide a next action.
- No invented testimonials, licensing statements, awards, rates, claims, fees, guarantees, branch details or legal text.
- Every product’s displayed values match its approved record and calculator assumptions.
- All editorial data mutations have server-side authorization, validation, confirmation for destructive actions and audit logging.
- Where data has legal/operational value, “delete” means a governed archive/anonymization path rather than untracked hard deletion.
- Light/dark mode, if approved, has semantic tokens, contrast checks, persistence, no flash of the wrong theme, and coverage across public and staff layouts.
- All public pages and populated CMS examples are tested at desktop and mobile widths; no inaccessible hover-only behavior or essential JS-only content.

## Open decisions and required inputs

1. Supplied screenshots resolve the ThemeForest visual comparison for light-theme Home and About only. Provide an accessible preview or approved screenshots if dark-theme, additional pages or responsive behavior should be reviewed.
2. **Confirmed:** light-first public pages with substantial dark sections; no site-wide Light/Dark/Auto toggle is planned in this slice.
3. Approved product, rate/fee/eligibility and legal sources remain required before regulated copy is populated. Build content structures only in the meantime.
4. No demo customer stories or financial claims are to be invented. The isolated local preview contains only clearly labelled demo product, fee, requirement, branch, and FAQ records in addition to the local development administrator. They exist for local visual/CRUD testing only and must not be copied to production or presented as real offers or verified branch information.

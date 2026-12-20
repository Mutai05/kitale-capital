# Kitale Capital Public Website Audit and Improvement Roadmap

**Audit date:** 20 December 2026
**Scope:** Public website, customer-facing journeys, public content and shared public navigation/footer.
**Implementation:** Core journey and calculator fixes are implemented. Responsive, accessibility, SEO and performance work has been expanded; operational review still remains. CMS and staff-dashboards are out of scope except where their content feeds the public site.

## Executive assessment

The public site has a coherent Kenyan financial-services identity, working core routes, product data, a multi-step application journey, support channels, local imagery and responsive templates. Recent work has improved its warm palette and introduced reduced-motion-aware movement. The main remaining weakness is acceptance and operational readiness: product discovery is still limited by the approved taxonomy, accessible behavior has not had a route-wide assistive-technology review, and production performance/editorial checks need owners.

Prioritize trust and task completion over adding more decorative effects. A customer should be able to understand product fit and costs, find credible assistance, complete an enquiry with a mobile keyboard, and recover from an error without losing progress. Keep visual animation subtle, never make essential information depend on it, and respect reduced-motion preferences.

## Evidence-based findings

### P0 — Conversion and task-completion defects

1. **Newsletter signup depends on HTMX.** The footer form had no standard `method` or `action`; with JavaScript disabled it defaulted to a GET request while the endpoint accepted only POST. The endpoint also used a weak `"@"` check instead of Django email validation. The form now has standard POST fallback and the endpoint validates email, returns clear inline HTMX feedback or a normal redirect/message, and anchors the visitor back to the signup.
2. **Product catalogue controls were incomplete.** The view already supported name search and customer-type filters, but the page only exposed category links. Pagination discarded all filters, making page two a different/unfiltered result. The catalogue now exposes search/category/customer type in one labelled responsive filter form, reports result count, and preserves filters through pagination.
3. **Mobile-menu keyboard behavior was incomplete.** The drawer declared itself modal but did not move focus into the panel, constrain Tab navigation, or return focus to its trigger after close. The shared public navigation now implements these behaviors, Escape handling, background inertness/scroll lock, and closes if a mobile drawer is left open while resizing to desktop.
4. **Contact-form requirements and validation feedback were incomplete.** The template used `novalidate`, required fields were not visibly distinguished and form-wide errors were not rendered. It now uses browser validation, identifies required fields, announces field errors and associates them with controls, preserves entered values, and adds name/telephone/email autocomplete and phone-keyboard hints. A malformed branch id in a submission could also raise an uncaught database `ValueError`; branch preselection now validates the GET id and leaves POST choice validation to the form.

### P1 — Trust, clarity and information architecture

1. **Homepage calculator wording overstated the interaction.** The “Quick Calculator” card only linked to the full calculator; it did not calculate inline. Rename the card and action to set accurate expectations.
2. **Filter and empty states need to preserve context.** The product listing now explains that no products match the current filters and offers a clear reset action. Verify any “all customer types” or category semantics against product governance before expanding the filter taxonomy.
3. **Public navigation is breakpoint-heavy.** Desktop navigation appears at the XL breakpoint; smaller laptops use the mobile drawer. This is responsive, but needs a route-wide interaction check at 768, 1024, 1279 and 1280px to ensure the drawer and desktop menu both remain comfortable and fully keyboard operable.
4. **Content governance can expose unsafe or misleading content.** Synthetic images are labelled illustrative; testimonial content must only be published with consent and verification. Product ranges, terms, branch details and campaign dates should remain sourced from approved records, never inferred from decorative copy.
5. **Homepage publishing needs editorial governance.** Active banners and featured testimonials with confirmed consent are presented on the homepage. Editors still need a repeatable verification, expiry, and consent process before publishing claims or customer stories.

### P1 — Accessibility and responsive quality

1. **Every form needs a final error-summary and field-error acceptance pass.** Contact, support, complaint and application steps now expose server errors through summaries and field associations; calculator results are announced and preserve entered values; newsletter and FAQ search have standard submission paths. Confirm this behavior with keyboard and screen-reader testing on every route.
2. **Focus and motion need page-wide verification.** The public shell uses IntersectionObserver reveals and subtle hover transitions. Content remains visible without JavaScript and reduced-motion disables effects; validate with keyboard, zoom, forced colors and reduced-motion rather than assuming CSS compliance.
3. **Images need performance-aware delivery.** Above-the-fold imagery should not be lazy-loaded; below-the-fold imagery should be lazy-loaded, dimensions reserved to prevent layout shift, and alt behavior should distinguish informative from decorative imagery. The product-catalogue hero now has high fetch priority; audit all public routes.
4. **Responsive acceptance must include intermediate widths and long content.** Recheck 320, 375, 768, 1024, 1279, 1280, 1440 and 1920 CSS pixels; test long product names, branch addresses, email addresses, validation messages, large text and a mobile keyboard.

### P2 — Search visibility, discoverability and operations

1. **Metadata coverage is broad; production verification remains.** The shared shell emits canonical, Open Graph and Twitter metadata from configured `SITE_URL`; core public listings/details have route-specific fields, and application/confirmation flows are excluded from indexing. Verify the canonical host, social images and sitemap against production.
2. **Search and taxonomy can further improve product discovery.** Product search now matches names, descriptions and categories. Customer-goal filters and sorting should follow an approved taxonomy and ranking policy. Preserve the server-rendered GET behavior and pagination.
3. **Performance and asset monitoring need a repeatable baseline.** Record production-like LCP/CLS/INP, page weight, image dimensions, cache behavior and third-party script cost. Current external Alpine, HTMX and font loading should have a documented reliability/hosting strategy.
4. **Public content inventory should have owners.** Review policy pages, rates/fees, branch hours, support contacts, campaign expiry, image rights/labels, SEO metadata, and page update dates in CMS publishing acceptance.

## Prioritized implementation phases

### P0 — Repair core customer journeys (current tranche)

- Implement usable product search, category and customer-type filters; preserve filters in pagination.
- Provide non-JavaScript newsletter submission and real email validation.
- Make the mobile navigation focus-managed and keyboard-contained.
- Restore native contact validation, required-field clarity and mobile autofill/telephone behavior.
- Correct misleading calculator copy and catalogue empty-state copy.
- Add focused tests for filter, pagination, newsletter, and contact form behavior.

**Exit:** each correction is covered by a regression test; browser checks pass at phone and desktop sizes; keyboard operation remains possible.

### P1 — Trustworthy conversion paths

- Audit product detail and calculator alignment: ranges, units, fees, repayment examples, disclaimers, and calculator assumptions must match approved product data.
- Review application entry links, contact/support escalation, complaints, branch directions and account login across the whole site.
- Decide and document policy for CMS-managed banners/testimonials and public image consent.
- Improve cross-links from information pages and articles to relevant product, calculator, support and application routes.

**Exit:** users can move from product discovery to informed enquiry without dead ends or unsupported claims.

### P2 — Accessibility and responsive acceptance

- Complete keyboard-only and screen-reader review for navigation, search/filter forms, accordions, validation, HTMX results and application progression; automated checks are not a WCAG conformance audit.
- Verify WCAG 2.2 AA contrast, semantic heading sequence, labels, accessible names, error announcements, focus visibility, 200% zoom, reduced motion and forced colors.
- Test all key routes at the widths listed above, including narrow-screen content extremes, 200% zoom and no-JavaScript behavior.
- Verify decorative/meaningful image alt text, reserved media dimensions, loading priority and visible illustrative-image captions.

**Exit:** no known critical accessibility blockers, no unintended overflow, and an auditable route-by-route test record.

### P3 — SEO, performance and content operations

- Extend the shared metadata contract to remaining high-value public routes and verify canonical URLs against the production host.
- Review sitemap/robots behavior, internal linking, duplicate URLs and pagination indexing.
- Establish real-device LCP/CLS/INP and page-weight baselines, then optimize assets/scripts based on measured results.
- Add CMS pre-publication checks for claims, links, metadata, image labels/rights, dates and mobile preview.

**Exit:** metadata is complete and unique where appropriate, page performance targets are measured, and editors have a repeatable quality gate.

## Implemented in this tranche

- Product filters expose existing server-side query support; pagination carries the active search/category/customer-type query.
- Customer-type filters include products explicitly for that customer and products offered to all customers; the duplicate “All Customers” filter option is omitted.
- Product result count and contextual no-results state added.
- Catalogue hero image is prioritized as above-the-fold media.
- Newsletter submission works with HTMX and standard POST; email uses Django validation and provides success/error feedback for both paths.
- Mobile navigation manages initial/return focus, traps keyboard Tab within the open panel, and closes on Escape.
- Contact form restores native constraints, identifies required fields, shows non-field errors, and supports mobile autofill/input keyboards.
- Homepage calculator copy now accurately describes a link to the full repayment calculator instead of suggesting an inline calculator.
- Active homepage banners and consent-confirmed featured testimonials are rendered; maintain editorial ownership, proof and consent records.
- Motion effects for public buttons and product imagery are scoped to the public site, avoiding unintended changes in staff workspaces.
- The full Django suite passed with 144 tests in the final polish validation.

## P1 continuation implemented

- Product pages now show the configured monthly interest rate alongside the method, explain percentage fees as a share of principal, and distinguish fees due upfront from fees included in instalments.
- The calculator is explicitly limited to monthly-term products because the approved rate is monthly. Non-monthly products link to a quote request instead of presenting a misleading monthly estimate; the estimate endpoint independently rejects unsupported products.
- Selecting a calculator product updates the amount and term bounds in the form, while the server remains authoritative. Decimal loan amounts are accepted without a misleading KES 1,000 step.
- The shared calculator and product quick-estimate forms now have standard POST fallbacks as well as HTMX enhancement; non-JavaScript submissions return the complete calculator page with results/errors and preserve entered values.
- Upfront charges no longer inflate the scheduled monthly instalment. Results disclose upfront fees separately, include them in total estimated cost, and show a distinct final payment for interest-only or bullet products.
- Reducing-balance instalments now include configured fees charged across instalments, without counting those fees twice.
- Product configuration rejects enabling the monthly calculator for day/week terms and rejects negative fees. Application forms use the selected product's term unit in labels and validation.
- Historical calculator snapshots retain an unknown upfront-fee split as null; new snapshots preserve the upfront amount.

## Deferred recommendations

- Customer-goal filters and product sorting need an approved taxonomy and ranking policy.
- Production editorial governance for banner claims, testimonial consent, approved rates/fees and image rights remains an operational responsibility.
- Production verification of `SITE_URL`, canonical URLs, sitemap and social previews remains required.
- Confirm privacy, terms, cookie and credit-disclosure CMS pages are published before launch; do not replace absent legal copy with invented policy text.
- Formal WCAG review, real-device performance measurement and route-wide acceptance at 200% zoom remain outstanding.

## Final polish tranche

- Added canonical, Open Graph and Twitter metadata with configured canonical origin and route-path canonicals that omit tracking/query parameters.
- Wired configured SEO titles/descriptions into home, product catalogue/details, resource catalogue/articles, calculator, branches, contact, support, FAQs, campaigns and CMS-managed pages; added safe site defaults and a shared social-image fallback.
- Product search now covers product name, short/full description and category; FAQ search also has a standard GET fallback.
- Added no-JavaScript primary mobile navigation and accessible error summaries/field associations for support, complaints and application steps. HTMX is deferred to avoid blocking document parsing.
- Sitemap excludes application entry and avoids a false per-request last-modified timestamp; application, success and unsubscribe flows have noindex metadata.
- Added forced-colors focus outlines while preserving reduced-motion behavior.
- Regression tests cover product/article/page metadata, configured canonical host, product search, FAQ fallback, sitemap omissions, no-JavaScript nav and invalid-form associations.
- Sixteen primary public routes were checked at 320, 375, 768, 1024, 1279, 1280, 1440 and 1920 CSS pixels (128 route/viewport cases); none produced document-level horizontal scrolling.
- Mobile navigation focus, Tab wrap, Escape and focus return passed manual in-browser checks. With JavaScript disabled, seven public routes returned successfully; the mobile navigation fallback, FAQ disclosure/search and newsletter POST were exercised.
- Primary public routes were smoke-checked in a migrated, seeded preview database; privacy, terms, cookie and credit-disclosure returned 404 because those published CMS records were not present in the preview and still require production verification.

Manual screen-reader/real-device acceptance, route-wide no-JavaScript checks, 200% zoom review, and production performance measurement are not represented by the automated test suite and remain before claiming formal WCAG conformance or a production performance target.

# Kitale Capital — Website and Platform Design Revamp

**Status:** Implementation in progress

**Scope:** Public website, customer portal, CMS, and Administration dashboard
**Specification references:** `design-overhaul-specification.md`, `responsiveness.md`, `dashboard-architecture.md`, `kitale-capital-updated-specification.md`, `kitale-capital-technical-dev-specification.md`, `system-modules-features-functionalities-workflow.md`, and `sample-website-reference.md`

## Current implementation checkpoint

- **R0 — Audit:** complete. This document captures the findings, image brief, phased work and acceptance criteria.
- **R1 — Shared foundation:** initial brand tokens, typography, focus/reduced-motion behavior, reusable surface styles and responsive shell refinements are implemented. A full WCAG contrast and keyboard audit remains.
- **R2 — Public journey:** the homepage, product listing/detail, global navigation and footer have the first visual refresh and use the new illustrative imagery. The homepage was smoke-tested at 320, 375, 768, 1024, 1280 and 1440px; product listing, product detail and the application entry route returned successfully without horizontal overflow or broken images at 375 and 1024px. Customer support and formal complaints have separate responsive journeys; branch directory/detail and FAQ pages have responsive search, cards and disclosures. About, corporate responsibility, how-to-apply and financial resources listing/article pages now use improved editorial layouts and properly labelled illustrative photography. These public routes were checked at 320, 375, 768, 1024 and 1440px without horizontal overflow or broken images. The shared mobile navigation now presents a full-viewport drawer; browser checks confirmed the drawer fills the viewport, stays readable above page content, and does not introduce horizontal overflow. Remaining public routes and full accessibility/performance reviews remain in scope.
- **R2 — Warmer public theme:** major flat navy hero and callout backgrounds on contact, support, complaints, FAQs, branches, campaigns, CMS pages, the homepage calculator panel and product detail CTA now use warm animated gradients or a navy-to-teal accent gradient. The top information bar and footer use coordinated gradients. Contact and support heroes include clearly labelled illustrative Kenyan microfinance imagery. Reduced-motion handling is retained. Browser checks of nine public routes at 320px and 1440px returned HTTP 200 without horizontal overflow or broken images; the contact photo and gradient were visually checked at mobile width.
- **R2 — Public motion:** shared public-page sections now reveal on scroll with a brief stagger; product imagery and primary actions have restrained hover motion. The reveal enhancement is progressive: content remains visible without JavaScript or `IntersectionObserver`, and reduced-motion preferences disable the motion. Browser checks confirmed all eight homepage sections reveal while scrolling, with no horizontal overflow; reduced-motion mode skipped reveal setup and disabled transitions/ambient animation.
- **R2 — Application journey follow-up:** all six application steps now share an accessible, responsive progress panel; the form, upload, consent, review and confirmation screens use consistent surfaces, readable mobile review fields and stacked touch-friendly actions. The application flow was exercised through review without final submission, and all six form/review routes returned HTTP 200 without horizontal overflow at 320, 375, 768, 1024 and 1440px.
- **R3 — Administration:** the dashboard and workspace shell have refreshed cards, wider content, active primary navigation, mobile navigation, working task/complaint/campaign destinations and responsive application records. Remaining admin screens, role-specific responsive checks and table-level mobile reviews are still in scope.
- **R4 — CMS:** the shell, dashboard and page-list experience have initial layout updates; create-page navigation now uses its real route. Editor, preview, publication and permission-state reviews remain.
- **R5 — Customer portal:** the shell, dashboard, mobile navigation and empty/warning states have initial updates. The remaining account routes and authenticated-device checks remain.
- **R6 — Quality:** the Tailwind build, Django system check, migration consistency check and complete 88-test Django suite pass. Browser smoke checks covered resource listing/detail and About, Corporate Responsibility and How to Apply at 320, 375, 768, 1024 and 1440px, with no horizontal overflow or broken images; branch/FAQ checks and interactions are recorded in the earlier checkpoint. This is not a substitute for the full route, accessibility, performance and device-width acceptance matrix below.

## Executive direction

Kitale Capital should present as a trusted Kenyan financial-services company with a polished digital product—not as a generic template assembled from disconnected cards. Preserve the established navy/gold brand cues, but give them stronger contrast, warmer surfaces, a confident green accent, editorial-quality local photography, and a consistent type and spacing system.

The public website is a customer-acquisition and education experience. The customer portal is a calm, reassuring self-service experience. The CMS and Administration dashboard are distinct productivity workspaces that share components and accessibility standards, not one layout copied four times.

All work remains server-rendered with Django templates, Tailwind/DaisyUI, HTMX and Alpine.js. Avoid introducing a client-side application framework, large chart dependency, or hosting requirement that conflicts with the existing specifications and cPanel deployment target.

## Audit findings

These observations come from the current templates, shared browser view, existing image assets, and the original project specifications.

### Brand and visual hierarchy

- The current visual language relies heavily on deep navy, pale gray and muted gold. It is restrained, but without brighter secondary accents, varied surfaces or strong editorial imagery, the result feels flat and low-energy.
- The homepage is composed mostly of text and interchangeable rectangular cards. It has no distinctive story, locally grounded visual system, or clear progression from customer need to product choice to next action.
- Type, spacing, borders and surface treatments are not applied consistently across the public site, CMS, Administration and portal. The design system exists in CSS, but many templates continue to mix utility defaults and raw gray classes.
- Sidebar-based environments share nearly identical navy chrome. The CMS has little contextual identity, and the portal changes visual language abruptly from the public website.

### Imagery and content

- The public homepage only has two local photographic assets and reuses them across hero and product cards.
- `small-business-retail.webp` depicts a clothing store with conspicuous US Navy/flag imagery; it is not appropriate for a Kenyan microfinance brand.
- `financial-consultation.webp` is a generic office discussion, not clearly Kenyan and not a strong wide hero image.
- Product and branch records can have uploaded images, but the public layout falls back to repeated generic images or abstract gradients. There is no coherent image brief, crop strategy, responsive delivery convention, or alt-text standard.
- Avoid competitor branding, copied layouts, unverified customer success claims, fabricated loan terms, and imagery that implies guaranteed approval.

### Responsive layout and usability

- The shared browser screenshot showed the four-column footer extending beyond a 1024px viewport. Long contact values and grid children can force intrinsic-width overflow.
- Footer and hero layouts are not sufficiently deliberate at intermediate widths. “Desktop until a breakpoint, then stacked” is not enough for 768–1100px tablet/laptop widths.
- The product image, main navigation, trust points and CTA groups need explicit behavior at small screen widths, including narrow phones and safe-area insets.
- Admin and CMS use an overlay drawer on mobile, but the Administration layout does not provide a compact persistent primary navigation pattern. Tables and dashboard cards need constrained, tested mobile presentations.
- Public forms, application steps, product discovery and account screens need consistent touch targets, inline feedback, and spacing that works with on-screen keyboards.
- Several staff navigation entries still render “coming soon” links even though the task, complaint and campaign workflows now exist. This is both a navigation defect and a trust signal.

### Interaction and accessibility

- Keyboard focus, hover, active-page and expanded-menu states need to be consistently visible and announced.
- The public mobile menu should close on navigation and Escape, prevent background interaction while open, and retain correct `aria-expanded`/dialog semantics.
- Responsive layouts must not depend on hover-only interactions.
- Use meaningful image descriptions for content photography; decorative images should have empty alt text.
- Respect reduced-motion preferences and do not animate financial values in ways that imply live or guaranteed outcomes.

## Design principles

1. **Trust through clarity:** clear terms, readable copy, realistic imagery, and explicit next steps.
2. **Kenyan context without cliché:** people, businesses and places that feel locally credible; avoid tokenistic props or staged “loan handover” imagery.
3. **Content before decoration:** every section answers a customer question or advances a useful task.
4. **Progressive disclosure:** summaries first, details when requested; no unnecessarily long dashboards or forms.
5. **Responsive by design:** test key components at phone, tablet, laptop and wide desktop widths.
6. **One brand, four purposeful environments:** shared tokens and components, distinct interaction patterns for marketing, self-service, publishing and operations.
7. **Accessible sophistication:** strong contrast, clear focus, keyboard operation, touch controls, reduced motion and semantic HTML.
8. **Operationally sustainable:** reuse existing Django/HTMX/Alpine patterns and optimize images for the current hosting setup.

## Visual system proposal

The existing navy and gold remain recognizable brand anchors. Use brighter, more intentional accents and warmer surfaces rather than replacing the brand with an unrelated palette.

| Token | Direction | Usage |
|---|---|---|
| `navy` | Deep ink navy, retained | Brand, public hero, workspace navigation |
| `emerald` | Saturated but dark enough for readable text | Primary positive action, local-growth accent, selected states |
| `gold` | Brighter harvest gold than the current muted beige | Primary highlight, small emphasis, icon and CTA accent |
| `coral` | Restrained warm accent | Editorial highlights only; never status-critical |
| `canvas` | Warm porcelain/off-white | Public section backgrounds and application workspaces |
| `surface` | White | Forms, cards and dashboards |
| `ink/body/muted` | High-contrast text ramp | Headings, body copy, secondary information |
| Semantic status | Accessible green, amber, red, blue | States, alerts and workflow badges only |

Final color values must be centralized in `tailwind.config.js`, reflected in DaisyUI theme variables, and checked for WCAG 2.2 AA contrast. Do not scatter one-off brand hex values through templates.

Typography:

- Load the same display and body fonts in every environment; headings use the display family and operational text uses a readable sans-serif.
- Use a small, responsive type scale with short line lengths for prose and consistent heading rhythm.
- Keep reference numbers and technical identifiers in a tabular or monospace style only when it improves scanning.

Components:

- 44px minimum standard control height, with 44×44px preferred touch targets.
- Consistent input, button, status-badge, card, empty-state and focus styles.
- Restrained elevation; use surface contrast and spacing before shadows.
- Fluid page gutters and readable max-widths; use `min-width: 0` on grid/flex children and safe wrapping for long emails/IDs.
- Do not use DaisyUI and bespoke classes to render the same control with conflicting brand behavior.

## Information architecture and layout direction

### Public website

- Strong editorial hero with one original Kenyan small-business/customer-service image, a concise value proposition and two clear actions.
- Product discovery organized by customer need and product category; no repeated image fallback or unverified rates.
- Clear, comparable product facts, eligibility and documents with an obvious calculator/application path.
- A compact “how it works” sequence, trust/support content, real branch discovery, financial education, FAQs and a focused conversion close.
- About, community, contact and support pages should use the same editorial grid, visual rhythm and photographic treatment.
- Mobile navigation becomes a usable drawer with a prominent Apply action; avoid crowding top navigation.
- Forms use grouped fields, visible progress, clear errors and submission/loading confirmation.

### Customer portal

- Carry the public logo, typography, color and tone into the account experience.
- Prioritize application status, required customer actions and support; use compact cards and focused detail views.
- Preserve the mobile bottom navigation and safe-area spacing; use larger controls and clear empty states.

### Administration dashboard

- Keep a stable workspace shell, but redesign hierarchy, page headers, KPI cards, tables, filters, empty states and record detail views as one system.
- Replace dead navigation with real destinations and highlight the current section.
- Mobile uses a clear drawer and, where practical, a compact primary action/navigation row. Dense tables must become record cards or provide deliberate, labelled horizontal scrolling.
- Keep data visualization sparse and decision-oriented; do not add charting complexity without a real operational question and accessible text alternative.

### CMS

- Visually distinguish content publishing from operational administration while sharing core tokens and accessible controls.
- Improve editor scannability: clear content status, save/publish actions, previews, upload guidance, and focused side panels.
- Keep complex editing in dedicated pages; do not add fragile drag/drop or `contenteditable` functionality unless a tested editor requirement justifies it.

## Photo and illustration brief

Create a small, consistent set of original, editorial-quality images that can be reused with purpose:

1. Hero: Kenyan woman entrepreneur and a financial adviser reviewing business records in a bright, credible local business setting.
2. Retail: Kenyan shopkeeper organizing stock and reviewing a ledger in a well-kept neighborhood shop.
3. Agriculture: Kenyan farmer/agribusiness owner at a produce operation, with realistic regional details and natural light.
4. Asset finance: Kenyan small-business owner beside a work vehicle or delivery vehicle in an ordinary business context; no visible make/model logo.
5. Branch/service: Kenyan customer speaking with a staff member in a modern, approachable local office.
6. Optional editorial portraits: a small, diverse set for customer stories only after real, consented stories exist.

Image rules:

- Generate original images or use assets with verified permission and record the source/license.
- Do not imply that pictured people are actual customers or staff. Never pair synthetic imagery with fabricated quotes, outcomes, or testimonials.
- Avoid money handovers, piles of cash, luxury/status cues, identifiable personal data, brand logos, distorted hands/faces, and claims of guaranteed approval.
- Store optimized WebP derivatives at sensible dimensions; use `srcset`/`sizes` where responsive crops exist, meaningful `alt`, fixed aspect ratios and lazy-loading below the fold.
- Use `fetchpriority="high"` only on the actual above-the-fold hero image.
- Provide art direction and crop position per component; do not use one fallback for unrelated product categories.
- Keep portraits respectful and representative without portraying poverty or vulnerability as a marketing prop.

## Phased implementation plan

### Phase R0 — Audit, content inventory and acceptance baseline

- Map public, portal, CMS and admin routes to their current templates and primary user tasks.
- Inventory all local photography, logos, icons, duplicated image use, broken URLs, placeholder links, and responsive overflow.
- Confirm actual product names, eligibility, branch information and CTA destinations against approved project content; do not invent rates or financial promises.
- Establish baseline screenshots and an issue list for 320, 375, 768, 1024, 1280 and 1440px widths.
- **Exit:** approved page inventory, accessibility/performance criteria and image/content brief.

### Phase R1 — Shared design foundation

- Refine centralized color and typography tokens while retaining brand recognition.
- Consolidate button, input, card, badge, table, page-header, notice, empty-state and responsive container patterns.
- Load consistent font families across public, admin, CMS and portal; use sensible system-font fallbacks.
- Fix global box sizing, horizontal overflow, long-word wrapping, focus visibility, reduced motion and safe-area behavior.
- Establish a responsive spacing/type scale and document component examples.
- **Exit:** reusable components render consistently in every environment; contrast and keyboard checks pass.

### Phase R2 — Public website and customer journey

- Rebuild navigation, footer and homepage narrative with stronger local imagery and responsive editorial layouts.
- Redesign product list/detail, calculator entry points, application wizard, contact/support, branches, resources and company pages in priority order.
- Make product requirements, fees/terms (where approved), application steps and contact routes easy to scan.
- Add image crop variants, descriptions, loading behavior and an asset attribution record.
- **Exit:** the top customer journeys can be completed comfortably from narrow phone to large desktop; no invented promises; no horizontal overflow.

### Phase R3 — Administration operations

- Refine shell, active navigation, page headers, task/application/support/complaint workflows, filters, tables, empty states and mobile detail views.
- Replace all dead/placeholder links with implemented destinations and permission-aware visibility.
- Keep task completion, complaint review, application decisions and customer communications visually distinct and auditable.
- **Exit:** staff can identify location, priority and next action quickly on desktop and mobile; role restrictions remain server-enforced.

### Phase R4 — CMS publishing workflow

- Give CMS its own clear visual identity while preserving common components.
- Improve content list status, create/edit/upload, preview, publication/review actions and responsive layouts.
- Test workflow states with real role permissions; preserve unsaved form input where safe and appropriate.
- **Exit:** editors can create, preview, route for review, publish and verify content without layout confusion.

### Phase R5 — Customer portal continuity

- Align portal login, dashboard, application details, document actions, support and profile with public branding.
- Prioritize customer action needed and current application state; present safe empty/onboarding states.
- Verify mobile bottom navigation, safe-area padding, keyboard forms and clear authenticated context.
- **Exit:** customer can identify the account environment, next action, status and support route without assistance.

### Phase R6 — Quality, accessibility and performance

- Test every key route at 320, 375, 768, 1024, 1280, 1440 and 1920px, including intermediate widths.
- Check no unintended horizontal scrolling, clipped content, overlapping CTAs, unreadable tables or obscured mobile controls.
- Run keyboard-only, focus, reduced-motion, screen-reader semantics, contrast and form-error checks against WCAG 2.2 AA.
- Validate optimized image sizes, lazy-loading, LCP image priority, caching and static-file behavior for the intended host.
- Capture before/after screenshots for public homepage, product detail, application flow, admin overview/list, CMS editor, and portal.
- **Exit:** accessibility, responsive, performance and functional acceptance checks pass; no regression in existing Django workflows.

## Acceptance criteria

- All principal public, portal, CMS and administration workflows remain functional.
- No placeholder navigation or dead `href="#"` links for implemented features.
- No horizontal page overflow at supported widths; intentional table scrolling is labelled and contained.
- No repeated irrelevant photography; every image has a planned crop and correct alt behavior.
- Touch controls meet target sizing, forms remain usable at 320px width, and text zoom does not break layouts.
- Fonts and brand tokens are consistent across the four environments.
- Color contrast meets WCAG 2.2 AA for normal text and interactive controls.
- Reduced-motion preferences are respected; decorative animation never obscures information.
- Existing access control, financial copy and audit behavior are unchanged by visual-only work.
- Production assets build successfully and do not depend on an unavailable third-party runtime.

## Implementation notes

- The first implementation pass should prioritize the broken image context, richer but accessible brand tokens, responsive header/footer/homepage, and real staff routes.
- The first three locally stored illustrative photographs were generated through Pollinations.ai: business-owner financial guidance, neighborhood retail, and a Kenyan agribusiness setting. They are illustrative—not photos of Kitale Capital customers or staff—and must not be used beside fabricated testimonials or outcomes. Recheck the provider's terms before any redistribution beyond this project.
- The full CMS/editor, portal, and remaining public-detail route redesign follows in phases; this document is the acceptance roadmap, not a claim that every screen is already overhauled.
- The original technical specifications are authoritative for platform architecture, roles, product facts, compliance, and deployment. The sample competitor analysis is inspiration for information organization only; do not reproduce its branding, text, photographs, or proprietary visual treatment.

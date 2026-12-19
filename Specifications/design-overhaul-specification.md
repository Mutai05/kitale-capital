# Kitale Capital — Design Overhaul Specification

**Date:** December 2026  
**Status:** Approved for implementation  
**Scope:** Public website · Administration dashboard · CMS dashboard · Customer portal

---

## Part 1 — Design Audit: Current Gaps, Flaws, and Bugs

### 1.1 Global / Foundation Issues

**Typography inconsistency**
Manrope is declared in `tailwind.config.js` as the display font but no Manrope weight is loaded from Google Fonts in `administration/base.html` (only Inter is loaded). The CMS and portal base templates load only Inter. Result: headings everywhere fall back to Inter. The font pairing intended by the design — Manrope for headings, Inter for body — is never realised.

**Missing SVG assets**
`tailwind.config.js` references `static 'images/kitale-capital-mark.svg'` and `kitale-capital-mark-reverse.svg`. Neither file exists. Every page that references them gets a broken image or missing favicon. The admin sidebar shows a broken 32×32 image where the logo should be.

**Colour token mismatch**
`input.css` uses `text-ink`, `bg-canvas`, `border-line`, `text-slate-*` extensively. These tokens ARE defined in `tailwind.config.js` (`ink: "#0F172A"`, `line: "#E4E7EC"`, `canvas: "#F8FAFC"`). However, most templates still use raw DaisyUI/Tailwind classes (`text-gray-700`, `border-gray-200`, `bg-gray-50`) mixed with the custom tokens. The result is visual inconsistency — some borders are `#E4E7EC`, others are `#E5E7EB`, creating a dirty mixed grey palette throughout.

**Broken sidebar URLs**
`administration/base.html` contains links to `administration:complaints:list`, `administration:tasks:list`, and `administration:campaigns:list` — none of which exist. Every page load that renders the sidebar generates a `NoReverseMatch` error in template rendering, causing a 500 on any admin screen. This is a **critical bug**.

**DaisyUI theme not driving components correctly**
The `kitalecapital` DaisyUI theme defines `primary: "#14243A"` (navy). But templates use custom `.btn-primary-kit` classes rather than DaisyUI's `btn-primary`. DaisyUI component styles (`modal`, `dropdown`, `tabs`, `badge`) look like a different site because they use the DaisyUI base theme colours, not the brand navy. The two systems are in conflict — custom classes and DaisyUI classes produce different visual results for semantically identical elements.

**No loading states on forms**
Contact, support, newsletter, and application forms have no visual submission feedback. Users clicking Submit see nothing happen for 1–3 seconds while Django processes. The HTMX `htmx-indicator` class exists in `input.css` but is not applied to any public form submit button.

---

### 1.2 Public Website

**Homepage hero — not premium**
The hero is a pure CSS gradient with a floating card mockup on the right. There is no real imagery, the gold CTA button floats disconnected from a visual hierarchy, and the trust indicators below the CTAs (`Fast Processing`, `Transparent Fees`, `Dedicated Support`) are three inline icon+text rows with no visual weight. The hero looks like a code example, not a premium financial institution.

**Homepage sections lack visual rhythm**
Sections alternate between `bg-brand-bg` and `bg-white` but with no visual differentiation in content density or spacing. The "How It Works" section uses four inline cards on a white background — indistinguishable from the product cards section above it. There is no breathing room between content groups.

**Navigation — no active state**
The navbar renders all links in the same `text-gray-700` colour regardless of which page is active. There is no indicator showing the user where they are in the site. The mega menu product dropdown has no keyboard trap or proper `aria-expanded` management.

**Product cards — truncated, low density**
Product cards show 18-word truncated descriptions. On mobile the two-column action buttons (`Learn More` / `Apply`) are squeezed to ~80px each. The card image placeholder (gradient + emoji) looks placeholder-like on the live site rather than a deliberate design choice.

**Product detail page — wall of unstyled text**
The description, eligibility, benefits, and requirements sections are plain `linebreaks` rendered text in a `prose` container. With no product having rich structured content seeded, these sections are empty boxes with an empty `<p>` tag. The page scrolls through 15 near-empty sections with no visual hierarchy.

**Calculator — cheap appearance**
The calculator form is a plain white card with two unstyled `input-bordered` inputs and a blue button. The result partial (`_result.html`) renders in a dark navy card that appears below the form with no transition. The "Apply for This Loan" button inside the result card is gold-on-navy but looks disconnected from the form above it.

**Application wizard — no visual quality**
Step forms have a `form-section` wrapper with standard DaisyUI borders. The step progress strip added recently uses small coloured circles that look like pagination dots rather than a step indicator. Steps 2 and 3 show unlabelled bare inputs with no field grouping or white space between sections.

**Branches list — no imagery, monotone**
All four seeded branches have no `featured_image`. The placeholder is an SVG building icon on a gradient. All four cards look identical. There is no map, no visual differentiation between locations, and no sense of the company's physical presence.

**Contact and support forms — basic**
Both forms are a vertical stack of labelled inputs with no visual grouping, section headers, or breathing room. The sidebar on the contact page shows contact details as a plain `<ul>` without icons or card treatment. The form fields use `input-bordered` which renders with the DaisyUI default border colour, not the brand `line` token.

**Footer — information-dense but visually flat**
The footer has four columns but no visual weight difference between section headings and links. The newsletter form added recently sits below the main footer grid in a narrow band. Social media icons are very small (w-8 h-8) and use `bg-navy-800` backgrounds that are barely distinguishable from the main navy background.

---

### 1.3 Administration Dashboard

**Sidebar — broken links causing 500 errors**
`complaints:list`, `tasks:list`, and `campaigns:list` URL names do not exist. The sidebar template raises `NoReverseMatch` on render. This breaks every administration page. **This must be fixed before anything else.**

**KPI cards — no sparkline or trend context**
KPI cards show a large number and a label. There is no comparison context (vs. yesterday, vs. last week), no trend direction arrow, and no sparkline. Numbers without context are not useful for operational decisions.

**Dashboard charts — inline CSS bars only**
The status and product charts are horizontal `div` bars with `widthratio`-calculated inline `width` percentages. The 7-day sparkline is vertical `div` bars. These work functionally but look like a developer wireframe. No labels are visible on hover without JavaScript tooltips.

**Data tables — no empty-state illustrations**
When a table has no rows, it shows `<td colspan="N">No applications yet.</td>` — plain grey text centred in a large white card. No icon, no call-to-action, no direction.

**Forms — raw `form.as_p`**
The staff form (`staff/form.html`) uses `{{ form.as_p }}` for the TOTP confirm form. The 2FA setup form renders `{{ form.as_p }}` with default Django paragraph rendering — unstyled, inconsistent with the rest of the dashboard.

**No page-level active state in sidebar**
Sidebar links use `{% if request.resolver_match.url_name == 'dashboard' %}sidebar-link-active{% endif %}` only for the dashboard. All other links are always rendered as inactive even when the user is on that page.

**Mobile — not usable**
The administration dashboard on mobile is unusable. The sidebar collapses but `mobileSidebarOpen` requires a JavaScript event that fires before Alpine is loaded. Tables overflow their containers horizontally. KPI cards overflow on screens narrower than 480px. The top bar has only a hamburger icon with no context about which section the user is in.

**Products form — image upload invisible on mobile**
The `file-input` for `featured_image` in the products form has no width constraint and overflows on screens < 480px.

---

### 1.4 CMS Dashboard

**CMS has no brand identity of its own**
The CMS uses the same `bg-navy` sidebar as the administration dashboard. The only distinguishing visual element is the subtitle "Website Management" vs "Administration". Staff users working in both environments cannot tell at a glance which environment they are in.

**CMS article editor — monospace textarea**
The article body editor is a `font-mono text-sm` textarea. This is functional but signals to editors that they are typing code, not writing content. There is no toolbar, no formatting hints, and no preview button.

**CMS dashboard — sparse KPI display**
The CMS overview shows 6 KPI cards in a grid. Below them are two tables (recent pages, recent articles). The tables are identical in structure to the administration tables — no visual distinction between environments.

**Homepage sections editor — no preview**
The homepage sections editor shows a list of section cards with an Alpine inline editor. There is no way to see what the homepage will look like after saving a section without opening the public site in another tab. No live preview, no screenshot, no before/after comparison.

**Navigation menu editor — no drag-to-reorder**
The navigation items list shows items with an `order` number field that must be typed manually. There is no drag-to-reorder UI. Getting the order right requires knowing the existing numbers and typing the right value.

---

### 1.5 Customer Portal

**Portal is visually disconnected from the public site**
The portal uses a dark navy top bar and a bottom tab bar on mobile. The public site uses a white navbar with a navy top info bar. When a customer moves from the public site to the portal, the visual shift is jarring — different background, different font size, different button styles.

**Portal login page — no brand context**
The portal login page (`portal/login.html`) extends `portal/base.html`, which has a minimal dark top bar. The login page therefore shows the customer a navy bar saying "My Account" before they have logged in — with no company name, no tagline, no reassurance about what they are logging into.

**Portal dashboard — information too sparse**
The portal dashboard shows KPI numbers and two lists. There are no call-to-action prompts for empty states. A new customer who has only submitted one application sees "1 Application, 0 Open Tickets" and two list cards. There is no onboarding prompt, no "What to expect next" section, and no help link.

**Portal application list — no search or filter**
Applications are listed in reverse-chronological order with no search, no filter by status, and no date range. A customer with many applications cannot find a specific one efficiently.

---

## Part 2 — Design Overhaul Implementation Phases

---

### Phase D1 — Critical Bug Fixes (before any design work)

**Scope:** Fix broken URLs in sidebar, load correct fonts, create missing SVG assets

**Deliverables:**
1. Remove or stub the three broken sidebar URL references (`complaints:list`, `tasks:list`, `campaigns:list`) with `#` placeholders and add a `<!-- TODO: wire when module is built -->` comment
2. Create `static/images/kitale-capital-mark.svg` — a simple KIC monogram mark in navy
3. Create `static/images/kitale-capital-mark-reverse.svg` — same mark in white/gold for dark backgrounds
4. Add Manrope font loading to `administration/base.html`, `cms/base.html`, and `portal/base.html`
5. Standardise all templates to use brand tokens (`border-line`, `text-ink`, `bg-canvas`) rather than raw Tailwind grey classes

---

### Phase D2 — Design System Foundation

**Scope:** Establish a complete, consistent token and component system that all three environments share

**Token refinements (tailwind.config.js):**
```
Surface levels:
  bg-canvas   (#F8FAFC) — page background
  bg-surface  (#FFFFFF) — card/panel background  
  bg-raised   (#F1F5F9) — table row hover, input background

Text levels:
  text-ink    (#0F172A) — primary headings
  text-body   (#334155) — body copy
  text-muted  (#64748B) — secondary labels, hints
  text-faint  (#94A3B8) — placeholders, disabled

Border:
  border-line     (#E2E8F0) — default borders
  border-line-md  (#CBD5E1) — focus-visible borders

Interactive:
  ring-brand  (#2563EB/15%) — focus ring

Semantic status (keep existing, add):
  status-warning  bg-amber-50 / text-amber-800 / border-amber-200
  status-info     bg-sky-50   / text-sky-800   / border-sky-200
```

**Typography scale:**
- Display (h1 public, dashboard page titles): Manrope 700, 32–48px, `tracking-tight`
- Heading (h2 sections): Manrope 700, 20–28px
- Body: Inter 400, 14–16px, `leading-relaxed`
- Label: Inter 600, 11–13px, `uppercase tracking-wide`
- Mono: `ui-monospace`, 12–13px (reference numbers, code)

**Component standards:**
All three environments must use exactly the same:
- Input height: 44px (`h-11`)
- Border radius: 8px (`rounded-lg`) for inputs/buttons, 12px (`rounded-xl`) for cards
- Focus ring: `ring-2 ring-brand-blue/20 border-brand-blue` on `:focus-visible`
- Button heights: primary 44px, secondary 40px, small 32px
- Form field spacing: 20px gap between fields, 32px gap between sections

---

### Phase D3 — Public Website Design Overhaul

**3.1 Homepage**

Hero section:
- Replace pure-gradient background with a layered approach: geometric SVG pattern overlay on navy gradient, giving texture without photography
- Add a "trust ribbon" row below CTAs: regulatory notice / years active / branch count — with divider lines between items, rendered as small stat badges
- Replace the floating calculator card with an animated repayment counter that counts up to a sample figure — purely decorative, links to the full calculator

Product cards:
- Increase to `rounded-2xl` corners
- Add a coloured top border per product category (use gold for salary, blue for logbook, green for business)
- Show interest rate indicator as a subtle pill badge: `From X%/mo`
- Minimum card height with `min-h-[380px]` so grid rows are uniform

How It Works:
- Replace 4 stacked text blocks with a horizontal timeline on desktop, vertical accordion on mobile
- Add a connecting line between step circles
- Each step has a micro-illustration (SVG icons, not emoji)

Calculator CTA section:
- Add a 3-column stats bar (number of products, max loan amount, max term) with dividers

Branch cards:
- Add a coloured county/region identifier dot on the card top-left
- Show operating hours status: "Open now" in green or "Closed" in red based on current time

**3.2 Navigation**

- Add active state: `border-b-2 border-navy` on current page link
- Mega menu: add product category icons (SVG) next to each category name
- Mobile drawer: close on route change (Alpine `$watch`)
- Sticky navbar: add `backdrop-blur-md bg-white/95` on scroll

**3.3 Product Detail Page**

- Add a sticky "Apply" sidebar on desktop that remains visible as the user scrolls the main content column
- Key facts bar: use icon+value pairs in a row with coloured background bands
- Eligibility and requirements: convert plain text to icon-prefixed list items (tick for eligibility, document icon for requirements)
- Calculator: embed inline, not in a sidebar card, so the user can estimate without scrolling

**3.4 Application Wizard**

- Redesign the progress indicator: larger numbered circles (40px), connecting lines between them, label below each circle
- Form sections: add a section heading with a coloured left border, group related fields (name fields, contact fields, location fields) with internal spacing
- Input fields: use the standard 44px height, `rounded-lg`, with floating label animation on focus (Alpine.js)
- Review step: render a summary card per section with a "pencil" edit icon in the top-right corner

**3.5 Contact and Support**

- Contact form: split into two columns on desktop (form left, contact info right)
- Form fields: add icon prefixes to phone, email, and select fields
- Support form: add a category selector with icon cards (not a plain `<select>`)

---

### Phase D4 — Administration Dashboard Design Overhaul

**4.1 Layout**

- Sidebar width: 240px expanded, 64px collapsed (icon-only). Currently correct — ensure the icon-only state shows tooltip labels on hover
- Top bar: add a global search input (HTMX, searches applications + customers by reference/name/phone)
- Top bar right: add a notification bell with a count badge, a quick "New Application" shortcut, and an avatar dropdown menu (settings, change password, 2FA, sign out)
- Page content area: use `max-w-screen-2xl mx-auto` for consistent maximum reading width

**4.2 KPI Cards**

Replace the plain large-number cards with a card design that includes:
- Number (large, bold)
- Label (small caps)
- Trend indicator: coloured arrow + "vs yesterday" or "vs last 7 days"
- Sparkline: a 7-point SVG path showing the last 7 days' trend
- Action shortcut in bottom-right corner (e.g. "View new" on the New Applications card)

**4.3 Charts**

- Replace the CSS bar charts with Chart.js (CDN, 50 KB gzip) — the only external library addition
- Dashboard: Doughnut chart for status distribution, Bar chart for products, Line chart for the 7-day trend
- Reports overview: the same charts with date-range filter controls
- All charts use the brand colour palette: navy/gold for primary data, grey for secondary

**4.4 Data Tables**

- Add a column-header sort indicator (▲/▼ icons) — HTMX GET with `?sort=field&dir=asc`
- Empty states: illustrated empty state component (SVG illustration + heading + subtext + CTA button)
- Mobile: tables collapse to stacked record cards below 768px breakpoint
- Row actions: hover reveals a contextual action menu (3-dot icon) rather than inline buttons on every row

**4.5 Forms**

- Section cards: white card with a navy left border and a section title
- Field groups: grey `surface-subtle` background (`bg-slate-50`) grouping related fields
- Validation: inline field-level errors with red border + error message below (not Django messages at top of page)
- Confirm dialogs: replace `onsubmit="return confirm()"` with an Alpine.js modal dialog

**4.6 Sidebar Active States**

- Use `request.resolver_match.url_name` for all sidebar links, not just the dashboard
- Group active state detection into a template tag: `{% active_link url_names 'sidebar-link-active' %}`

**4.7 Mobile**

- Replace the broken mobile sidebar with a proper `fixed inset-y-0 left-0 z-50` drawer with an overlay
- Add a persistent bottom navigation bar (5 icons: Dashboard, Applications, Customers, Support, More)
- Tables: horizontal scroll with sticky first column (`position: sticky; left: 0`)
- KPI cards: 2-column grid on mobile, 3 on tablet, 6 on desktop

---

### Phase D5 — CMS Dashboard Design Overhaul

**5.1 Visual Differentiation from Administration**

The CMS must be immediately recognisable as a different environment:
- Sidebar: `bg-slate-800` (dark grey-blue) instead of `bg-navy` (deep navy)
- Logo area: show "Kitale Capital CMS" with a small pencil/edit icon badge
- Top bar accent: `border-b-2 border-gold` on the top bar

**5.2 Content Editor Improvements**

Article editor:
- Replace the monospace textarea with a styled `contenteditable` div (no dependency) that provides:
  - Toolbar: Bold / Italic / Heading 2 / Heading 3 / Bullet list / Numbered list / Link
  - Live character/word count
  - Auto-saves to `sessionStorage` to prevent loss on accidental navigation
  - Preview button: renders content in a modal using the public blog detail template

Page editor:
- Same toolbar as article editor
- Add a "Current URL" field that shows the full live URL and opens in a new tab

**5.3 Homepage Sections Editor**

- Add a drag-to-reorder handle on each section card (Alpine.js + HTML drag events)
- Show a mini preview of each section's current content below the form (collapsed by default)
- Add an "enabled/disabled" pill on the card right side (colour-coded green/grey)

**5.4 Navigation Menu Editor**

- Add drag-to-reorder for menu items using Alpine.js sortable pattern
- Dropdown children: indented under parent with a `└` indicator
- Validation: warn if `to_path` does not start with `/` and is not a full URL

---

### Phase D6 — Customer Portal Design Overhaul

**6.1 Brand Continuity**

The portal must feel like an extension of the public website, not a separate product:
- Replace the dark navy top bar with the same white navbar from the public site
- Add the site logo in the top-left, linking to the public homepage
- Portal-specific indicator: a small "My Account" pill badge next to the logo

**6.2 Login and Registration**

- Full-page centred layout with the public site hero gradient as the background
- Login card: white, `rounded-2xl`, `shadow-2xl`, same visual treatment as the administration login
- Registration: multi-step — Step 1: enter phone, Step 2: set password (ready for OTP in Phase 9)

**6.3 Dashboard**

- Greeting: `Good morning, [First Name]` with a subtle time-of-day variant
- Application status timeline: a visual horizontal step tracker showing the customer's most recent application's current stage
- Document prompt: if any application is in `documents_requested` status, show a prominent amber card with the specific documents required and a direct upload button
- Quick actions: 4 icon-cards (Apply Again, Ask a Question, Find a Branch, Download Statement placeholder)

**6.4 Application List and Detail**

- Application list: add status filter tabs at the top (All / Active / Closed)
- Application detail: tabbed interface (Overview / Documents / Activity) matching the administration detail screen's structure
- Document upload: drag-and-drop zone in addition to the file picker

**6.5 Mobile Bottom Navigation**

- Keep the existing 4-tab bottom nav
- Add badge counts on Applications (new activity) and Support (open tickets)
- Active tab: `text-navy` with a 2px top border indicator above the icon

---

### Phase D7 — Animation, Interaction, and Polish

**Scope:** Add the micro-interactions that make the platform feel alive

**Page transitions:**
- Use HTMX `hx-push-url` with a progress bar on navigation (5px navy bar at top of page)

**Form interactions:**
- Input focus: `transition-all duration-150` on border colour change
- Button loading state: spinner replaces icon on submit, button disabled
- Success states: green checkmark animation on form submission

**Skeleton loaders:**
- HTMX-loaded content areas show animated skeleton placeholders before data arrives
- Dashboard KPI cards, table rows, and chart areas all have skeleton states

**Toast notifications:**
- Slide in from top-right, stack correctly, auto-dismiss after 5 s with a progress bar
- Error toasts stay until dismissed manually

**Scroll behaviour:**
- Sticky navbar adds `shadow-sm` after scrolling 60px (Alpine scroll watcher)
- "Back to top" button appears after scrolling 400px on long pages

---

## Part 3 — Implementation Priority

| Phase | Description | Effort | Priority |
|---|---|---|---|
| D1 | Critical bug fixes (broken URLs, missing SVGs, font loading) | 1 day | CRITICAL — do first |
| D2 | Design system foundation (tokens, component standards) | 1 day | High |
| D3 | Public website overhaul | 3 days | High |
| D4 | Administration dashboard overhaul | 3 days | High |
| D5 | CMS dashboard overhaul | 2 days | Medium |
| D6 | Customer portal overhaul | 2 days | Medium |
| D7 | Animation, interaction, polish | 1 day | Low |

---

## Part 4 — Technical Constraints

- No new Python dependencies unless essential
- Chart.js (CDN) is approved for the administration dashboard only
- No CSS preprocessors — Tailwind only
- All components must remain server-rendered — no React/Vue/Next
- All changes must pass the existing 39-test suite and the 20-point validation script
- The compiled `static/dist/main.css` must be regenerated after every CSS change and committed for cPanel deployment

---

*End of design specification*

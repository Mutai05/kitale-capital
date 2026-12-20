# Staff Dashboards and CMS Audit & Improvement Roadmap

**Scope:** Staff administration dashboard and reports, CMS dashboard and content tools, and the customer portal dashboard where it intersects with dashboard privacy and workflow.

**Method:** Direct review of routes, views, permissions, models, templates and existing tests. The shared browser tab is the public site; authenticated staff/CMS screens were not visually exercised. Treat the findings below as source-verified unless marked as a recommendation requiring product or policy confirmation.

## Executive summary

The project has useful foundations: separate administration, CMS and customer-portal areas; explicit role names; a product review workflow; branch-aware application/task logic; customer-owned portal queries; and audit logging in several sensitive workflows. The main operational risk is inconsistent enforcement. Some views use specific permissions and branch scoping, while neighboring dashboards, reports and CMS actions rely only on a broad “is an admin/CMS user” check.

Prioritize authorization and publishing correctness before expanding dashboard charts or adding more CMS controls. In particular:

1. Staff dashboards, customer records and reports are not consistently restricted to a staff member's branch or role. A branch manager without a branch assignment can fall through to an unscoped application query.
2. CMS role checks protect some page actions but not article publishing, newsletter sends, navigation, banners, redirects, FAQs or testimonials.
3. Saving changes to already-published page/article records can update live content without review. The article “Publish” action behaves differently on create and edit.
4. Several CMS controls are disconnected from public output, and some dashboard counts/links do not match the features actually available.
5. Reporting date filters, ticket totals and redirect hit counts have correctness problems.

The customer portal dashboard is better scoped in the reviewed paths: application and ticket queries filter to the signed-in account's customer, and ticket/application detail lookups include customer ownership. That pattern should be reused consistently in staff dashboards and reports.

## Follow-up implementation status

The findings below describe the source baseline reviewed for the audit. The following changes have since been implemented and covered by focused regression tests:

- Branch managers now fail closed without an assigned branch. Staff dashboard, customer, application, support, task and report queries apply the applicable branch/officer scope; report roles are checked before returning or exporting data.
- Report date filters now apply both bounds, and CSV cells beginning with spreadsheet formula characters are neutralized.
- CMS page/article routes enforce editor, reviewer and publisher capabilities; published content cannot be silently edited in place. CMS login is throttled, and both CMS and administration logout now require POST.
- Newsletter sends are persisted as broadcasts with recipient snapshots, bounded resumable batches, unsubscribe checks and explicit failed-recipient retries. Deployment still needs to schedule or invoke `send_newsletter_broadcasts`.
- Redirect hit counts use atomic increments. Staff desktop/mobile navigation points to implemented task, complaint and campaign routes.
- Public navigation consumes main, mobile, footer-primary and footer-secondary menus; device visibility, child links, external-tab behavior and CMS ordering controls are wired through.
- Homepage section enablement is now respected, and the `about`, `why_us` and `testimonials` sections, active in-date banners and consent-confirmed testimonials render publicly.
- Testimonial consent state and confirmation time are stored; publication is blocked until staff record consent, and revocation immediately unpublishes the testimonial.
- CMS dashboard cards now expose the existing banner/testimonial/article counts, the staff trend chart has a table alternative, and unresolved-ticket wording matches the query.

The following items remain open and are not represented as complete:

- Published page/article revisions, preview-and-approve without taking the current version offline, and rollback history.
- Validated edit forms and consistent upload size/type/content checks for CMS media; banner editing/scheduling and preview workflows remain limited.
- Consistent audit records for all CMS mutations and exports; testimonial consent currently records confirmation state/time, not the underlying consent document.
- Homepage section ordering is stored by the CMS but the public template still has a fixed section sequence. Public page metadata such as `Page.meta_title` also needs a control-to-output review.
- An operational scheduler/worker for newsletter delivery and authenticated browser QA across staff roles and responsive breakpoints.

## Findings

### P0 — Authorization, privacy and publication integrity

#### 1. Staff dashboards and reports are broader than their role/branch scopes

`accounts.views.administration_dashboard` checks only `is_admin_user`, then aggregates all customers, applications and tickets and shows the ten latest applications. It does not apply the `branch_scope` helper. A `BRANCH_MANAGER` therefore receives global dashboard counts and recent application data rather than branch-local information.

The same broad gate is used by many administration views and reports. For example, customer list/detail and report exports use `_require_admin` without a role or branch filter. The applications list applies branch scoping, but adjacent customer, support and reporting screens do not consistently follow it. Reports can include applicant names, phone numbers, email addresses, requested amounts and customer details.

**Impact:** unnecessary exposure of customer financial and personally identifiable information across branches and job functions; dashboard counts can also mislead branch operations.

**Recommendation:** define server-side access scopes by data type and apply them in querysets before filtering, aggregation, detail lookup and export. Use least privilege for read access as well as mutations. Give reports officers aggregate-only reports by default, and require explicit authorization for identifiable exports.

#### 2. Missing branch assignment fails open in application scope

`accounts.permissions.branch_scope` returns `None` for a branch manager with no assigned branch. `applications_list` filters only when the returned value is not `None`; consequently, `None` means “no restriction” and produces the global application list. The staff create/edit form permits an empty branch assignment. The tasks subsystem has a test for a branch manager without a branch and rejects access, so the two subsystems currently behave inconsistently.

**Impact:** a configuration mistake while creating or editing a branch manager can grant that user cross-branch application visibility and actions.

**Recommendation:** represent scope explicitly (for example, global, branch, or deny) rather than overloading `None`. Fail closed when a branch-scoped role has no branch; block activation or save until a branch is assigned. Apply the same rule to list, detail, action, report and export queries.

#### 3. CMS authorization is enforced inconsistently

`cms_app.views._require_cms` checks only whether the account belongs to any CMS role. Page create/edit has additional editor/publisher role checks, but article routes and most other CMS mutators do not. In particular:

- `cms_article_publish` accepts any value in `Article.Status.choices` from any CMS user.
- `cms_article_edit` handles `action=publish` without a publisher-role check.
- Homepage sections, navigation, redirects, banners, FAQs, testimonials, subscriber suppression and newsletter broadcasts use only `_require_cms`.
- `CONTENT_REVIEWER`, `MEDIA_MANAGER` and `SEO_MANAGER` exist as distinct roles, but those roles are not consistently used to gate the corresponding tools.

**Impact:** a role intended for editing or media work can perform publishing, SEO, subscriber-data or broadcast actions outside its apparent responsibility.

**Recommendation:** centralize permissions per capability and enforce them in every view/service, not only in templates. Define and test a role/capability matrix; use distinct permissions for content edit, review, publish, media, SEO/redirects, subscriber export and newsletter send. Return 403 for authenticated users without permission rather than relying on hidden navigation.

#### 4. Published content can be changed without review

In `cms_page_edit`, the `save` action saves the bound `PageForm` while leaving the existing status unchanged. Editing a published page therefore keeps it published and makes the edited copy live immediately. `cms_article_edit` has the same behavior for a published article: the `save` action mutates its fields and saves without changing its published status or requiring review.

The page publish action also permits a publisher to publish a draft directly; it does not require the page to be pending review or record a separate review decision. Article workflows are less constrained still.

**Impact:** content changes can bypass the intended review boundary; accidental edits, incorrect financial claims or unapproved wording may go live immediately, with no draft preview or version rollback.

**Recommendation:** introduce an explicit draft/revision workflow for already-published content. Save edits as a non-public revision, require a reviewer/publisher transition, retain the previous published revision for rollback, and record who submitted/reviewed/published each revision.

### P1 — Workflow correctness and operational usability

#### 5. The article Publish control is inconsistent on create versus edit

The article editor presents a Publish button when creating an article. `cms_article_create` does not inspect the submitted action and always saves the new record with `Article.Status.DRAFT`. In contrast, editing an existing article with `action=publish` immediately sets it to published.

**Impact:** the same control has different outcomes depending on whether the record already exists; new articles cannot be published using the visible action, while existing ones can be published without a role check.

**Recommendation:** route create and edit through one validated form/service and one transition function. The UI should only present actions the user's role and the record's current status permit.

#### 6. Staff navigation contains dead links for implemented modules

The administration sidebar and mobile bar use `href="#"` with `data-coming-soon` for Tasks; the desktop menu also does this for Complaints and Campaigns. These routes already exist under administration and have templates/views. The dashboard's “Open task queue” button uses the real task route, so the task module is reachable from one location but appears unavailable in shared navigation.

**Impact:** staff may conclude that available tools are unfinished; mobile navigation offers no working route to Tasks.

**Recommendation:** replace placeholders with named route links where the module is authorized. Where a feature is genuinely unavailable, render a non-link status indicator instead of an anchor that jumps to the top of the page.

#### 7. Dashboard KPIs and report periods are misleading or incomplete

- The staff dashboard computes `active_products` but does not render it.
- The “Open tickets” KPI counts only `SupportTicket.Status.OPEN`, excluding assigned, in-progress, awaiting-customer, escalated and reopened. If the intended measure is all unresolved work, it is undercounted; confirm the business definition and label accordingly.
- The dashboard mixes all-time application status totals, 30-day product totals and a 7-day trend without a shared period selector or clear “all time” label. The report overview also combines date-filtered applications with all-time open-ticket and pending-application counts.
- In reports, the overview's customer/enquiry/ticket totals use a lower date bound but ignore the selected `until` date. Customer and support reports also ignore `until`; the applications report does apply both bounds.

**Impact:** users can compare unlike periods, and selected end dates do not consistently constrain report counts as the UI implies.

**Recommendation:** define KPI semantics and time windows explicitly; decide which ticket statuses count as unresolved; apply inclusive date bounds consistently and test boundary dates, empty ranges and reversed ranges. Show “as of” timestamps and timezone.

#### 8. CMS controls do not consistently affect public pages

Some CMS content is wired correctly, but there are verified gaps:

- Homepage section fields are consumed for hero, featured products, how-it-works, calculator, branches, resources, FAQs and final CTA. The `about`, `why_us` and `testimonials` section keys are not referenced by the homepage template; the model's `body` field is also not rendered.
- Banner and testimonial records are managed in the CMS, and the CMS dashboard counts them, but no public view/template consumes those records. Enabling or creating them therefore does not publish them to the website.
- The generic public page template uses `page.title` for the HTML title and does not use the CMS `Page.meta_title` field. The meta description is used. Article metadata is rendered.
- The CMS dashboard computes active-banner/testimonial and draft-article counts, but the dashboard template does not display those values or provide a corresponding “needs attention” queue.

**Impact:** editors can spend time changing content that has no visible effect, or may mistake an “active” status for public visibility.

**Recommendation:** create a control-to-public-output inventory. For each CMS field, either connect it to a named public component and add a preview/test, or remove/disable the control until it is supported. Clarify “saved”, “enabled”, “approved” and “published” in both the editor and dashboard.

#### 9. Navigation configuration is only partially implemented

The public context processor loads only the main and footer-primary menus. The model also offers footer-secondary and mobile locations, which the processor does not load. `_menu_items` checks `desktop_visible` but does not use `mobile_visible`, and it applies the same menu data to desktop and mobile. The CMS description promises a one-level dropdown, but the add-item endpoint can select any item in the menu as a parent, allowing deeper trees that the template may not render consistently. Existing items have an add-time order field; although a reorder action exists server-side, the template has no clear reorder control.

**Impact:** editors can configure menu locations or visibility options that have no effect; complex hierarchies and ordering are difficult to manage safely.

**Recommendation:** support each exposed location/visibility field end-to-end, or remove unused choices. Enforce maximum hierarchy depth and parent/menu consistency, validate URLs and ordering, and add explicit edit/reorder controls with a preview.

#### 10. Redirect hit counts stop increasing after the first cached hit

The redirect middleware caches `Redirect` instances. On each matching request it executes `update(hits=redirect.hits + 1)` using the cached object's original `hits` value. Since the cached object is not refreshed after the queryset update, later requests keep setting the same value rather than incrementing the current database value.

**Recommendation:** use an atomic database expression such as `F("hits") + 1`, or move hit metrics to an analytics/event store. Add a test issuing multiple hits against one cached redirect.

#### 11. Newsletter broadcasts are synchronous and not safely resumable

`cms_newsletter_send` loops through every active subscriber during the web request. `send_email_notification` calls Django's synchronous `send_mail` for each recipient. A preview is shown, but the send step is a hidden-field POST and has no persisted campaign/job state, idempotency key or resumable batch progress.

**Impact:** large lists can exceed request timeouts; a retry after a partial failure may send duplicates; staff cannot reliably distinguish completed, pending and failed recipients.

**Recommendation:** persist a broadcast record and recipient snapshot, enqueue bounded batches, track per-recipient delivery, make retries idempotent and report a final summary. Restrict send permission and record who approved/dispatched it.

#### 12. Content forms and audit trails vary by feature

Page content uses `PageForm`, but article fields are assigned directly from `request.POST`; banner and article image uploads are also assigned directly from `request.FILES` without a bound validation form. Homepage/navigation inputs have ad hoc parsing, including an unguarded `int()` conversion for navigation display order. Several mutations (homepage edits, navigation changes, FAQ/banner/testimonial changes and subscriber exports/suppression) do not consistently create audit events. The article editor disables browser validation, and server-side validation is incomplete on edit. Testimonial consent is described in the CMS as a prerequisite, but there is no persisted consent evidence on the testimonial record.

**Impact:** malformed submissions can cause server errors or silently retain old values; uploaded files and links lack a consistent validation policy; operational changes are harder to investigate.

**Recommendation:** use validated Django forms for each edit/create action, preserve invalid input with actionable field errors, validate file size/type/content and link schemes, add CSRF-safe confirmation for destructive actions, and audit consequential changes consistently.

### P2 — Accessibility, performance, authentication and test coverage

#### 13. Administration sidebar has a tablet-width close/toggle gap

In `templates/administration/base.html`, the close control and scrim are hidden at `md` (768px), while the compact bottom “More” control remains until `lg` (1024px). Between 768px and 1023px, “More” sets `mobileSidebarOpen=true` rather than toggling it. The header toggle remains visible but changes the separate `sidebarOpen` state at that width, so it does not close the panel opened by “More”; the user can be left with no visible way to close it.

**Recommendation:** use one responsive drawer state and expose an operable close control at every breakpoint where the sidebar overlays or changes the content width. Add keyboard focus entry/return, Escape handling, `aria-expanded`, and a tablet-width browser test.

#### 14. Dashboard charts are not equivalent for assistive technology

Status bars expose internal status keys such as `contact_pending`; the daily chart places counts only in `title` tooltips on bar elements and does not render the counts in visible text or a data table. Color and hover are therefore doing too much work.

**Recommendation:** use human-readable labels, include counts in the DOM, provide a compact table/list alternative, and label charts/regions semantically. Verify keyboard and screen-reader access.

#### 15. Dashboard aggregation makes repeated queries per request

The administration dashboard runs seven separate per-day application count queries for its trend, in addition to KPI, status and product queries. Date transforms such as `submitted_at__date` can also make index use less predictable. This is not a correctness issue at current scale, but grows with traffic and record volume.

**Recommendation:** aggregate the 7-day trend in one database query (for example, date truncation and grouping), add/verify indexes for operational filters, and measure query count and response time before optimizing further.

#### 16. Authentication and state-changing action conventions need tightening

The administration login has rate limiting; the CMS login does not use the same limiter. Both dashboard logout actions are ordinary GET links, and TOTP is optional per staff account. These are policy/defense gaps rather than proof of a compromise.

**Recommendation:** apply consistent login throttling, decide whether MFA is mandatory for privileged roles, use POST forms for logout, and test lockout/redirect/2FA flows. Keep user-facing permission failures explicit.

#### 17. Automated coverage is concentrated on a few workflows

`apps/cms_app/tests.py` covers CMS TOTP staging, page draft creation/page publish denial, and newsletter preview/send. It does not cover article role checks, published-record edits, banner/testimonial/FAQ/navigation/redirect behavior, public content wiring or CMS exports. `apps/accounts/tests.py` focuses on private document downloads rather than the administration dashboard, customer views, branch scoping or reports. Task tests do cover branch/task access, including an unassigned branch manager; equivalent dashboard/report cases are needed.

**Recommendation:** add tests from the role matrix and workflow transitions below before treating these areas as release-ready. Include page and report authorization, public visibility, date-window behavior and end-to-end CMS create → review → publish → unpublish.

## Recommended staff/CMS role matrix

Treat this as a proposed policy to confirm with business owners; role names alone do not prove the intended separation.

| Capability | Suggested roles |
|---|---|
| View branch applications/customers | Assigned branch staff only; global exceptions explicitly granted |
| Edit page/article drafts | Content Editor, Website Manager |
| Review and return content | Content Reviewer; cannot publish their own content |
| Publish/unpublish content | Publisher, CMS Admin, System Admin; only reviewed revisions |
| Manage navigation/homepage presentation | Website Manager, CMS Admin |
| Manage banners/images/testimonial assets | Media Manager, Marketing Manager, CMS Admin |
| Manage redirects/SEO metadata | SEO Manager, Website Manager, CMS Admin |
| Export subscriber/customer PII | Explicitly authorized roles; log each export |
| Send newsletters | Marketing Manager/CMS Admin after preview and approval |
| View aggregate reports | Reports Officer and explicitly authorized managers |
| View audit/security logs | System Admin/Super Admin |

## Implementation phases

### Phase 0 — Close data-isolation and CMS permission gaps

- Create shared authorization/query-scope helpers for branch-scoped staff; fail closed when a branch manager has no branch.
- Apply scope to dashboard aggregates, customer/application/support list/detail views, reports and CSV exports.
- Separate read permissions from write/publish permissions for administration and CMS routes.
- Enforce publisher/reviewer capabilities in every article/page mutation; prevent edits to live content from changing the published copy.
- Add regression tests for branch manager with a branch, branch manager without a branch, cross-branch detail/export attempts, CMS role matrix and unauthorized publish/send actions.

**Exit:** no unscoped access through dashboard, report, detail, export or mutation routes; denied access is consistent and tested.

### Phase 1 — Make operational dashboards truthful and navigable

- Replace implemented `href="#"` placeholders with named routes; keep disabled features visibly disabled.
- Agree definitions for open/unresolved tickets, follow-ups, date ranges and dashboard periods; apply them consistently.
- Add relevant branch filters and work queues (applications, tickets, complaints, tasks) while respecting role scopes.
- Add missing/high-value counts, remove unused context metrics, and surface pending content review in the CMS dashboard.
- Add visible data labels and text/table chart alternatives; fix the 768–1023px administration sidebar behavior.

**Exit:** each KPI matches the linked filtered list; dates and scopes are visible; no visible primary navigation action is a dead link.

### Phase 2 — Make CMS publishing deterministic

- Implement revisions/previews and a reviewed publish/unpublish transition for pages and articles.
- Make create/edit forms share validation and preserve submitted values/errors; make create-time Publish action either work with authorization or not appear.
- Connect or remove unsupported homepage sections, banner/testimonial controls, navigation locations/visibility options and meta fields.
- Add image alt text, rights/consent records for testimonials, scheduling fields for banners, and content preview on desktop/mobile.
- Validate all CMS link destinations, form values and media uploads; audit every consequential change.

**Exit:** every CMS control has tested public behavior or is clearly unavailable; editorial history can be reviewed and rolled back.

### Phase 3 — Reliable communications and reporting

- Move newsletter dispatch to a persisted background broadcast with batching, recipient status, retries and idempotency.
- Make report date filters inclusive and consistent; add branch/role filters before aggregation and export.
- Sanitize spreadsheet-bound CSV cells, minimize exported PII and audit exports.
- Fix redirect hit increments and add redirect loop/target validation and cache tests.
- Measure and optimize dashboard query count and time-window aggregations.

**Exit:** broadcasts can resume without duplicate sends; report totals match selected filters; export/redirect metrics are reliable.

### Phase 4 — Accessibility, authentication and release acceptance

- Test the CMS and administration interfaces at phone, tablet and desktop breakpoints with keyboard-only navigation, focus visibility, 200% zoom and screen readers.
- Add permission-aware empty/error states, confirmation for destructive actions, visible validation and status announcements.
- Enforce the agreed MFA policy and rate-limit authentication consistently.
- Create route-by-role test coverage and a repeatable authenticated browser QA checklist.

**Exit:** every role completes its allowed workflows and is denied unauthorized workflows; no critical keyboard, responsive, privacy or data-integrity blocker remains.

## Evidence limitations

- This review examined source, routes, templates, models and the tests present in the repository. The shared browser page is unauthenticated public content; CMS and staff layouts were not verified in an authenticated browser session.
- No production database, real subscriber list, deployment configuration or staff-role policy document was available for this review.
- Findings about intended role separation, public publication policy, testimonial consent retention and acceptable data-export roles require business/security-owner confirmation before implementation.

## Key files reviewed

- Administration dashboard, scopes and staff access: [accounts/views.py](../apps/accounts/views.py), [accounts/permissions.py](../apps/accounts/permissions.py), [accounts/admin_views.py](../apps/accounts/admin_views.py), [accounts/staff_views.py](../apps/accounts/staff_views.py)
- Reports and exports: [reports/views.py](../apps/reports/views.py)
- CMS workflows and regression tests: [cms_app/views.py](../apps/cms_app/views.py), [cms_app/tests.py](../apps/cms_app/tests.py)
- Public content wiring and CMS models: [core/context_processors.py](../apps/core/context_processors.py), [core/models.py](../apps/core/models.py), [public homepage](../templates/public/home/index.html), [generic public page template](../templates/public/pages/page.html)
- Redirect cache: [seo/middleware.py](../apps/seo/middleware.py), [seo/signals.py](../apps/seo/signals.py)
- Staff dashboard/navigation, CMS article editor and portal ownership checks: [administration base template](../templates/administration/base.html), [dashboard template](../templates/administration/dashboard/index.html), [article editor](../templates/cms/articles/edit.html), [portal/views.py](../apps/portal/views.py), [task access tests](../apps/tasks/tests.py)

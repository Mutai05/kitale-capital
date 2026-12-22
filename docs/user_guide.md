# Kitale Capital — Staff User Guide

## Environments

| Environment | URL | Who uses it |
|---|---|---|
| Public website | https://kitalecapital.co.ke/ | Visitors and customers |
| Administration | https://kitalecapital.co.ke/administration/ | All internal staff |
| CMS Dashboard | https://kitalecapital.co.ke/cms/ | Content and marketing team |

## Administration Dashboard

### Applications
- **List** — All applications with status filters and search
- **Detail** — Full application profile with tabs: Overview, Customer, Documents, Activities, Follow-ups
- **Status updates** — Only permitted next-state transitions are shown. Approved/Declined require a decision-maker role
- **Customer updates** — Status changes send transactional email/SMS when contact details are available; document requests include the secure portal link
- **Assignment** — Only active application officers, branch managers, and administrators can be assigned; the assigned officer is notified
- **Documents** — Upload via the Documents tab. Files go to private storage. Download requires authentication
- **Follow-ups** — Record each contact attempt with method and outcome

### CRM
- **Customers** — Searchable customer registry
- **Profile** — Applications, support tickets, notes, consent history

### Products
Publishing workflow: Draft → Pending Review → Approved → Published
- Product Manager creates/edits and submits for review
- Reviewer approves or returns for revision
- System Administrator publishes
- Material term changes (rate, amounts, terms) on a published product automatically return it to Pending Review

### Support Tickets
- View conversation threads
- Reply to customers (they receive an email if an address is on file)
- Add internal notes (never visible to customers)
- Update status, priority, and assigned officer
- Public support requests can be linked to an application only when its reference and phone number match

### Contact Enquiries
- Open an enquiry to read the full message and contact details
- Update status, assign an active operational officer, and add timestamped internal notes
- Branch managers see enquiries for their branch and enquiries without a selected branch
- New public enquiries automatically create a response task; assign the task to an officer and record the completion outcome

### Staff Tasks
- Open **Tasks** to create, assign, search, and filter work by status, priority, branch, or due date
- New applications, public enquiries, support tickets, and scheduled application follow-ups create linked tasks automatically
- Task references are unique; source-generated tasks are idempotent and do not duplicate when the same workflow event is retried
- Assigned staff can move tasks through permitted states and must record an outcome when completing a task
- Overdue is calculated from the due date and active status; it is not a stored status
- Branch managers can manage tasks within their assigned branch. Accounts without a branch assignment must be corrected before branch-scoped task management

### Formal Complaints
- Formal complaints are available in the Complaints workspace and remain linked to their originating support ticket
- Assign an investigator, record investigation details, and escalate with a destination department and reason
- Resolution approval must be performed by a different authorized reviewer than the investigator; approved resolutions are sent to the customer
- Reopen or close cases through the available actions; significant changes and escalations are audited
- SLA response, escalation, and resolution targets are configurable by support category and priority. A missing target is shown as **No target set**; targets must be configured by an administrator before being treated as operational commitments

### Campaigns
- Marketing Managers create campaigns and submit them for independent review
- A reviewer approves or rejects the campaign; only an approved campaign can be published
- Campaign records and approval workflows remain internal; campaign landing pages are no longer exposed on the public website
- Campaign records retain a validated same-site landing path for internal workflow data; no public campaign landing page is exposed
- Newsletter broadcast sends only to active subscribers and includes a unique unsubscribe link. Unsubscribed addresses are suppressed until the person explicitly signs up again

### Reports
- Overview: 30-day KPIs and breakdowns
- Applications, Customers, Support reports with CSV export
- Audit Log: all significant actions by user and IP
- Notification Log: all outbound email attempts

### Staff Management
(Super Admin / System Admin only)
- Create, edit, deactivate staff accounts
- Assign roles and branch access
- Reset passwords for emergency access

## CMS Dashboard

### Pages
- Content editors can create pages, save drafts, or submit pages for review
- Publishers, website managers, CMS administrators, and system administrators can publish or unpublish pages
- Edit title, introduction, body content, featured image, and SEO metadata without deploying code

### News & Articles
- Set article status (Draft, Pending Review, Published, Archived)

### Homepage Sections
- Enable/disable each section independently
- Edit heading, subheading, body, and CTA per section

### Banners, FAQs, Testimonials
- Manage from the CMS sidebar

### Newsletter Subscribers
- View and export subscribers; suppress an address using the unsubscribe action
- CMS users cannot reactivate a suppressed address. The subscriber must explicitly sign up again on the public site

## Security notes
- Never share your login credentials
- Log out after each session, especially on shared computers
- Use Forgot Password for self-service resets
- Contact a System Administrator if you believe your account has been compromised

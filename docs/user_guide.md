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
- Edit title, introduction, body content, and SEO metadata
- Publish/unpublish without deploying code

### News & Articles
- Set article status (Draft, Pending Review, Published, Archived)

### Homepage Sections
- Enable/disable each section independently
- Edit heading, subheading, body, and CTA per section

### Banners, FAQs, Testimonials
- Manage from the CMS sidebar

## Security notes
- Never share your login credentials
- Log out after each session, especially on shared computers
- Use Forgot Password for self-service resets
- Contact a System Administrator if you believe your account has been compromised

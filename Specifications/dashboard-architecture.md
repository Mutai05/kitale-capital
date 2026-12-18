Absolutely. I recommend structuring **Kitale Capital as two separate management environments**, each with its own dashboard, navigation, permissions and responsibilities, while sharing the same Django application, database and underlying services where appropriate.

This is an important architectural distinction: the CMS should manage the public-facing website, while the administrative dashboard should manage the internal business operations of Kitale Capital.

# **1. Overall system architecture**

**KITALE CAPITAL CORPORATE WEBSITE**

Public-facing website for customers, visitors and prospective clients

**CMS DASHBOARD**

Website management

Pages, content, news, CSR, contacts, media, SEO and public website settings.

**ADMINISTRATION DASHBOARD**

Internal business operations

CRM, applications, products, branches, support, reporting and system administration.

**SHARED DJANGO BACKEND**

Authentication · Permissions · MySQL · Notifications · Audit logs · File storage · Business services

**MYSQL DATABASE & PRIVATE/PUBLIC STORAGE**

The two dashboards should have separate login routes and user experiences. However, they can share Django authentication infrastructure, database models and selected services.

# **2. Dashboard One: Public Website CMS**

Independent website management environment

**Purpose:** To give the communications, marketing and website management team complete control over everything displayed on the Kitale Capital public website without requiring a developer to edit templates or database records manually.

Suggested URL:

`https://www.kitalecapital.co.ke/cms/`

Suggested login:

`https://www.kitalecapital.co.ke/cms/login/`

The CMS should have its own dashboard layout, sidebar, navigation, permissions and management workflows.

## **CMS navigation and modules**

I recommend the following structure.

**CMS DASHBOARD**

Website content management and publishing

**1. Website Overview**

- CMS Dashboard
- Website statistics
- Recent content updates
- Drafts awaiting publication
- Scheduled publications
- Recent administrator activity

**2. Website Pages**

- All Pages
- Create New Page
- Edit Pages
- Page Categories
- Page Sections and Layouts
- Draft Pages
- Published Pages
- Archived Pages

**3. Website Content**

- Homepage Content
- About Kitale Capital
- Company Profile
- Mission, Vision and Values
- Leadership and Management
- Corporate Governance
- Why Choose Us
- Frequently Asked Questions
- Testimonials
- Partners and Affiliations

**4. News & Updates**

- News Articles
- Press Releases
- Company Announcements
- Latest Updates
- Events
- Article Categories
- Tags
- Featured Articles
- Scheduled Posts
- Archived Articles

**5. Corporate Social Responsibility (CSR)**

- CSR Overview
- CSR Initiatives
- Community Projects
- Environmental Initiatives
- Education Support
- Financial Literacy Programmes
- CSR News and Updates
- CSR Photo Gallery

**6. Contact Information**

- Main Contact Information
- Head Office Details
- Telephone Numbers
- Email Addresses
- Social Media Accounts
- Working Hours
- Website Contact Details

**7. Media Library**

- Images
- Videos
- Documents
- Logos and Branding
- Upload Media
- Media Categories
- Image Alt Text
- File Management

**8. Website Navigation**

- Main Menu
- Header Navigation
- Footer Navigation
- Dropdown Menus
- Quick Links
- Social Media Links

**9. SEO Management**

- Page SEO
- Article SEO
- Meta Titles
- Meta Descriptions
- Open Graph Images
- URL Slugs
- XML Sitemap
- Robots.txt
- Redirect Management

**10. Website Configuration**

- Website Identity
- Logo and Favicon
- Theme Settings
- Homepage Configuration
- Footer Configuration
- Contact Details
- Social Media Configuration
- Cookie Notice
- Legal Pages

**11. CMS Administration**

- CMS Users
- CMS Roles and Permissions
- Content Approval Workflow
- Publishing Schedule
- CMS Activity Logs
- CMS Settings

## **How the CMS should work**

The CMS should provide a structured content publishing workflow.

For example, when an administrator wants to publish a company announcement:

1. **Create announcement**

   The editor opens News & Updates and creates a new announcement.
2. **Enter content**

   They enter the headline, article body, featured image, category, publication date and SEO information.
3. **Save draft**

   The content is saved without becoming visible on the public website.
4. **Review and approval**

   A designated content reviewer checks and approves the announcement.
5. **Publish**

   The authorised publisher publishes immediately or schedules publication.
6. **Display on website**

   The announcement automatically appears in the appropriate public website sections.

The same principle should apply to pages, CSR initiatives, press releases and other managed content.

### **CMS user roles**

| Role                    | Responsibilities                    |
| ----------------------- | ----------------------------------- |
| CMS Super Administrator | Full CMS control                    |
| Website Administrator   | Manage website settings and content |
| Content Editor          | Create and edit content             |
| Content Reviewer        | Review and approve submissions      |
| Publisher               | Publish and schedule content        |
| Media Manager           | Manage images, videos and documents |
| SEO Manager             | Manage search engine settings       |

A CMS user should not automatically gain access to customer financial records, loan applications or internal CRM information.

# **3. Dashboard Two: Internal Business Administration**

Business operations and customer management

Suggested URL:

`https://www.kitalecapital.co.ke/administration/`

Login:

`https://www.kitalecapital.co.ke/administration/login/`

This is the primary internal operational environment. It is where management, customer service personnel, branch staff, loan officers and administrators manage Kitale Capital's business operations.

I recommend the following main navigation.

## **Proposed administration sidebar**

**KITALE CAPITAL ADMINISTRATION**

Internal business environment

**1. Dashboard**

- Overview
- Business Performance
- Application Statistics
- Customer Statistics
- Branch Performance
- Pending Activities
- Notifications

**2. CRM – Customer Relationship Management**

- CRM Dashboard
- All Customers
- Individual Customers
- Business Customers
- Corporate Customers
- Customer Profiles
- Customer Activities
- Customer Interactions
- Customer Notes
- Customer Documents
- Customer Follow-ups
- Customer Segmentation
- Customer Communication History

**3. Applications Management**

- Applications Dashboard
- All Applications
- New Applications
- Pending Applications
- Under Review
- Additional Information Required
- Approved Applications
- Rejected Applications
- Withdrawn Applications
- Application Assignment
- Application Review
- Application Documents
- Application Activity History

**4. Products Management**

- Products Dashboard
- All Financial Products
- Create New Product
- Product Categories
- Product Descriptions
- Eligibility Requirements
- Required Documents
- Fees and Charges
- Interest and Pricing Configuration
- Product Availability
- Product Status
- Product Application Statistics

**5. Branch Management**

- Branch Dashboard
- All Branches
- Add New Branch
- Branch Information
- Branch Staff
- Branch Managers
- Branch Applications
- Branch Customers
- Branch Performance
- Branch Contact Information

**6. Customer Support**

- Support Dashboard
- All Support Tickets
- New Tickets
- Open Tickets
- Assigned Tickets
- Pending Responses
- Resolved Tickets
- Closed Tickets
- Complaints Management
- Customer Enquiries
- Support Categories
- Support Departments
- Ticket Assignment
- Escalations
- Service Level Monitoring
- Customer Feedback

**7. Reports & Analytics**

- Business Overview
- Customer Reports
- Application Reports
- Product Performance
- Branch Performance
- Customer Support Reports
- Staff Performance
- Enquiry Reports
- Conversion Reports
- Operational Reports
- Export Reports

**8. System Settings**

- General Settings
- Administration Users
- Roles and Permissions
- Departments
- Staff Management
- Notification Settings
- Email Configuration
- SMS Configuration
- WhatsApp Configuration
- Application Settings
- Reference Number Settings
- System Integrations
- Audit Logs
- Security Settings
- Backup and Maintenance

This is the core navigation. I would add several dedicated modules underneath it rather than forcing every operational function into the eight main sections.

# **4. Additional internal administration modules**

These modules will make the backend more comprehensive and practical for daily operations.

| Module                    | Main functionality                                                      |
| ------------------------- | ----------------------------------------------------------------------- |
| Tasks & Follow-ups        | Assign work, reminders, deadlines and follow-up activities              |
| Staff & HR Administration | Staff records, departments, branch assignments and account status       |
| Documents Management      | Secure customer and application document storage                        |
| Communications Centre     | Email, SMS, WhatsApp and internal notifications                         |
| Marketing & Campaigns     | Campaigns, customer segmentation and communication tracking             |
| Customer Feedback         | Surveys, ratings and feedback analysis                                  |
| Audit & Activity Logs     | Track user actions and changes across the system                        |
| Workflow Management       | Configure application and support processes                             |
| Integrations              | External APIs and payment/communication services                        |
| Financial Operations      | Future loan disbursements, repayments and reconciliation, if introduced |

These should be accessible according to permissions, not necessarily visible to every staff member.

# **5. Important distinction between the two environments**

The separation should be enforced both visually and technically.

| Functionality                         | CMS Dashboard        | Administration Dashboard |
| ------------------------------------- | -------------------- | ------------------------ |
| Create and edit website pages         |                      | —                        |
| Publish news and announcements        |                      | —                        |
| Manage CSR content                    |                      | —                        |
| Manage public contact information     |                      | —                        |
| Manage website menus and footer       |                      | —                        |
| Manage SEO and sitemap                |                      | —                        |
| Manage customer records               | —                    |                          |
| Manage loan applications              | —                    |                          |
| Manage financial products and terms   | —                    |                          |
| Manage branches and staff assignments | —                    |                          |
| Manage customer support tickets       | —                    |                          |
| Manage business reports               | —                    |                          |
| Manage internal users and permissions | CMS-specific users   | Business users           |
| Manage system-wide integrations       | Limited CMS settings |                          |

**One important exception:** Some information may be shared. For example, the CMS displays financial products on the public website, but the Administration Dashboard manages the actual product records, availability, pricing and operational configuration.

The CMS can control how those products are presented publicly, but it should not independently change financial terms.

# **6. How the two dashboards connect**

Consider the Products module.

**Administration Dashboard – Products Management**

An authorised product administrator creates a financial product, configures its eligibility requirements, fees, pricing and availability.

**Shared Product Data**

Django product model and MySQL database

**Public Website**

The website automatically displays the approved product information, descriptions, requirements and application links.

**CMS Dashboard**

The content team can manage promotional banners, featured product sections and editorial descriptions without changing the underlying financial configuration.

The same principle can apply to branches: the Administration Dashboard owns operational branch records, while the public website displays approved branch information.

# **7. Django architecture for the two dashboards**

I recommend a modular Django monolith with separate applications and URL namespaces.

A proposed project structure:

```
kitale_capital/
│
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── development.py
│   │   ├── production.py
│   │   └── testing.py
│   ├── urls.py
│   └── wsgi.py
│
├── apps/
│   │
│   ├── accounts/
│   ├── permissions/
│   │
│   ├── website/
│   ├── cms/
│   ├── cms_users/
│   ├── media_library/
│   ├── seo/
│   ├── publishing/
│   │
│   ├── administration/
│   ├── customers/
│   ├── crm/
│   ├── applications/
│   ├── products/
│   ├── branches/
│   ├── support/
│   ├── enquiries/
│   ├── tasks/
│   ├── staff/
│   ├── documents/
│   ├── notifications/
│   ├── communications/
│   ├── reports/
│   ├── marketing/
│   ├── integrations/
│   ├── audit/
│   └── workflows/
│
├── templates/
│   ├── public/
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
│   └── dist/
│
├── media/
├── private_storage/
├── scripts/
├── tests/
├── requirements/
├── .env.example
└── manage.py
```

The important distinction is that `cms` and `administration` are separate application environments, not merely two menu sections inside the same dashboard.

## **Suggested URL structure**

| Environment              | URL                             |
| ------------------------ | ------------------------------- |
| Public website           | `/`                             |
| CMS login                | `/cms/login/`                   |
| CMS dashboard            | `/cms/`                         |
| CMS pages                | `/cms/pages/`                   |
| CMS news                 | `/cms/news/`                    |
| CMS CSR                  | `/cms/csr/`                     |
| CMS media                | `/cms/media/`                   |
| CMS settings             | `/cms/settings/`                |
| Administration login     | `/administration/login/`        |
| Administration dashboard | `/administration/`              |
| CRM                      | `/administration/crm/`          |
| Applications             | `/administration/applications/` |
| Products                 | `/administration/products/`     |
| Branches                 | `/administration/branches/`     |
| Customer support         | `/administration/support/`      |
| Reports                  | `/administration/reports/`      |
| System settings          | `/administration/settings/`     |

# **8. Authentication and access control**

Although the two dashboards should be independent, I recommend using a common Django authentication foundation.

You can implement:

- Separate CMS and business-administration roles.
- Separate permission groups.
- Separate login destinations.
- Separate dashboard sessions or access policies where appropriate.
- Two-factor authentication for privileged users.
- Branch-level data restrictions.
- Department-level permissions.
- Audit logging for sensitive operations.

For example:

| User role                | CMS access           | Administration access    |
| ------------------------ | -------------------- | ------------------------ |
| CMS Administrator        | Full                 | None by default          |
| Content Editor           | Content editing      | None by default          |
| Content Publisher        | Publishing           | None by default          |
| CEO / Management         | Optional read access | Management access        |
| CRM Officer              | None                 | CRM                      |
| Loan Officer             | None                 | Assigned applications    |
| Branch Manager           | None                 | Own branch operations    |
| Customer Support Officer | None                 | Support                  |
| System Administrator     | Technical CMS access | Technical administration |

Do not rely on hiding menu items alone. Every view, form submission, HTMX endpoint and API endpoint must enforce server-side permissions.

# **9. Recommended final system structure**

My recommendation is to treat Kitale Capital as three distinct experiences:

## **1. Public Website**

Public

Corporate identity, financial products, company information, news, CSR, branches, contact information and customer acquisition.

## **2. CMS Dashboard**

Content team

Complete management of public website content, pages, media, publishing, SEO, news, CSR, contact information and website configuration.

## **3. Administration Dashboard**

Internal staff

CRM, applications, products, branches, customer support, tasks, staff, communications, reporting, workflows and system settings.

**A final architectural recommendation:** Keep the CMS and Administration Dashboard separate at the interface, permissions and URL levels, but do not build two disconnected Django projects. A single modular Django backend with shared MySQL data and carefully controlled services will be easier to maintain, deploy and operate on your cPanel hosting.

This structure also leaves room to introduce a fourth environment in the future: a **Customer Portal**, where customers can log in, view their applications, submit documents, receive updates and manage their interactions with Kitale Capital.

The next logical step is to turn this structure into the definitive Kitale Capital system specification, detailing every module, submodule, screen, database entity, permission and end-to-end workflow under these three environments.
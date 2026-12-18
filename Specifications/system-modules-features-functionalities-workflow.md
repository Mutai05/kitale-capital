# **KITALE CAPITAL**

## **Complete System Modules, Features, Functionalities and End-to-End Business Workflows**



Detailed functional and technical blueprint

Django + HTMX + Alpine.js + Tailwind CSS + DaisyUI + MySQL



This document expands the Kitale Capital technical specification into a comprehensive system functionality and operational workflow guide.

The objective is to define exactly what every module should do, how users interact with it, how information moves between modules, what administrators can manage, what happens behind the scenes, and how the entire platform operates from the first customer visit to application follow-up and eventual customer service.

**The guiding principle is that Kitale Capital should operate as an integrated financial-services business platform, not merely a corporate website.**

The platform will have two interconnected environments:

1. **Public-facing website:** The customer acquisition, marketing, financial product information, customer enquiries and application submission environment.
2. **Administrative and business management system:** The internal environment used by Kitale Capital staff to manage customers, products, applications, branches, enquiries, communications, content, reports and system operations.

The two environments must share the same database and business logic.

# **1. SYSTEM ARCHITECTURE AND USER ENVIRONMENTS**

## **1.1 Overall system structure**

The platform should be organised into the following major functional areas.

# **KITALE CAPITAL**

Integrated Financial Services Platform

**PUBLIC WEBSITE**

Customer-facing environment

- Homepage
- About Us
- Loan Products
- Calculators
- Applications
- Branches
- Contact
- Resources
- FAQs

**ADMINISTRATION**

Internal business environment

- Dashboard
- CRM
- Applications
- Products
- Branches
- Customer Support
- CMS
- Reports
- System Settings

**Shared Django business layer**

Customers & CRM

Loan Products

Application Workflow

Calculations

Communications

Permissions & Audit

Content Management

Reporting

**MySQL Database**

Centralised business records, relationships and transactions

External services

SMTP · SMS · WhatsApp Business · Maps · Future M-Pesa integrations

## **1.2 User environments**

The system will support several categories of users.

| User                     | Environment      | Main purpose                         |
| ------------------------ | ---------------- | ------------------------------------ |
| Website visitor          | Public           | Discover company and products        |
| Prospective customer     | Public           | Calculate, enquire and apply         |
| Existing customer        | Public initially | Contact support and submit enquiries |
| Super administrator      | Dashboard        | Full system control                  |
| System administrator     | Dashboard        | Technical administration             |
| Website manager          | Dashboard        | Manage website content               |
| Marketing officer        | Dashboard        | Manage campaigns and content         |
| Product manager          | Dashboard        | Manage financial products            |
| Application officer      | Dashboard        | Handle applications and follow-ups   |
| Branch manager           | Dashboard        | Manage branch operations             |
| Customer support officer | Dashboard        | Handle customer requests             |
| Reports officer          | Dashboard        | Access authorised reports            |

A future customer portal can introduce authenticated customer accounts, application tracking, statements and repayment services.

## **1.3 System-wide operational principles**

Every module should follow these principles:

- All important records must have unique identifiers.
- All important operations must have timestamps.
- Records must have clearly defined ownership.
- Sensitive operations must require appropriate permissions.
- Changes to important business records must be auditable.
- Customer information should be reusable across modules.
- Public website information should be managed through the CMS.
- Business logic must reside in Django, not JavaScript.
- HTMX should handle partial page interactions.
- Alpine.js should handle lightweight frontend state.
- MySQL should maintain data consistency through constraints and transactions.
- All financial values must use decimal arithmetic.

# **2. MODULE 01 – PUBLIC WEBSITE AND CORPORATE PRESENTATION**

Public-facing module

## **2.1 Purpose**

The public website is Kitale Capital's primary digital presence.

It should introduce the organisation, establish credibility, communicate its financial services and convert visitors into prospective customers.

It should provide a professional experience similar to an established financial institution.

The website must be dynamic and database-driven. Administrators should not need a developer to change ordinary website content.

## **2.2 Main website components**

### **A. Header and navigation management**

The header is displayed throughout the public website.

It should contain:

- Kitale Capital logo.
- Main navigation.
- Loan Products dropdown.
- About Us.
- Resources.
- Branches.
- Contact Us.
- Customer support contact.
- Apply Now button.

The navigation should support dropdowns and mega menus.

For example:

```
KITALE CAPITAL
--------------------------------------------------
Home | About Us | Loan Products | Resources
     | Branches | Contact Us          [Apply Now]
--------------------------------------------------
```

The Loan Products dropdown should dynamically display active product categories and featured products.

**Administrative functionality:**

Website administrators should be able to:

1. Create navigation menus.
2. Add navigation items.
3. Change menu labels.
4. Configure internal links.
5. Configure external links.
6. Add dropdown items.
7. Change item order.
8. Enable or disable navigation items.
9. Configure desktop and mobile visibility.

**End-to-end workflow:**

1. Administrator opens Website Management.
2. Selects Navigation.
3. Creates or edits a menu item.
4. Selects its destination.
5. Sets its position.
6. Saves the changes.
7. The website retrieves the updated menu from MySQL.
8. Visitors see the updated navigation.

### **B. Homepage management**

The homepage should be constructed from independently manageable sections.

| Section           | Functionality                         |
| ----------------- | ------------------------------------- |
| Hero              | Main corporate message and CTA        |
| Featured products | Promote selected loan products        |
| About             | Introduce Kitale Capital              |
| Why choose us     | Communicate approved differentiators  |
| How it works      | Explain the application journey       |
| Calculator        | Allow visitors to estimate repayments |
| Branches          | Display selected offices              |
| Testimonials      | Publish approved customer feedback    |
| Resources         | Promote financial education           |
| FAQs              | Answer common questions               |
| Final CTA         | Encourage enquiries and applications  |

**Administrative functionality:**

The administrator should be able to:

- Enable or disable sections.
- Change section headings.
- Edit descriptions.
- Upload images.
- Configure CTA labels.
- Configure CTA destinations.
- Change section order.
- Select featured products.
- Select featured branches.
- Preview the homepage before publishing.

**End-to-end workflow:**

1. Administrator opens Homepage Management.
2. Selects a section.
3. Edits its content.
4. Uploads images if necessary.
5. Configures its display settings.
6. Previews the result.
7. Publishes changes.
8. The public homepage renders the new content.

Use a section-based CMS rather than hardcoding the homepage content in the template.

### **C. Corporate information pages**

The website should support:

- About Us.
- Company Profile.
- Vision and Mission.
- Core Values.
- Management and Leadership.
- Corporate Responsibility.
- How to Apply.
- Contact Us.
- Legal and compliance information.

Each page should have:

- Page title.
- Slug.
- Introduction.
- Main content.
- Featured image.
- Optional page sections.
- SEO title.
- SEO description.
- Publication status.
- Publication date.

**Workflow:** An authorised content editor creates a page, saves it as a draft, previews it and submits it for approval. An authorised publisher reviews and publishes it.

### **D. Responsive website functionality**

The same website must work across desktop, tablet and mobile devices.

Specific functionality:

- Mobile navigation drawer.
- Responsive product cards.
- Mobile-friendly forms.
- Responsive images.
- Touch-friendly controls.
- Sticky application CTA where appropriate.
- Collapsible FAQ sections.
- Responsive calculators.

The mobile experience must not be treated as a reduced version of the desktop website. It should be designed as a complete experience in its own right.

# **3. MODULE 02 – LOAN PRODUCT CATALOGUE AND MANAGEMENT**

Core business module

## **3.1 Purpose**

This module manages all financing products offered by Kitale Capital.

It has two interconnected interfaces:

1. Public product catalogue, where customers discover financing options.
2. Administrative product management, where authorised staff create and manage those products.

The product catalogue must be entirely dynamic.

## **3.2 Product categorisation**

Products should be grouped into categories.

Proposed categories:

| Category               | Example products            |
| ---------------------- | --------------------------- |
| Personal Financing     | Personal Loans              |
| Salary Financing       | Check Off Loans             |
| Asset Financing        | Logbook Loans               |
| Business Financing     | SME Loans, Working Capital  |
| Property Financing     | Landlord Loans              |
| Agricultural Financing | Dairy Financing             |
| Import Financing       | Import Duty Financing       |
| Insurance Financing    | Insurance Premium Financing |

Categories must be configurable.

An administrator should be able to introduce new categories without modifying the application source code.

## **3.3 Public product catalogue**

URL:

`/loans/`

The catalogue should support:

**Product discovery**

- View all active products.
- View featured products.
- Browse by category.
- Search by product name.
- Filter by customer type.
- Filter by financing category.
- Open product details.
- Apply for a product.

**Product cards**

Each product card should display:

- Product image.
- Product name.
- Description.
- Intended customer.
- Indicative financing range, if approved.
- Learn More.
- Apply Now.

Only approved and published products should appear.

## **3.4 Individual product detail page**

URL:

`/loans/<slug>/`

Each product has a dedicated page.

Example:

`/loans/logbook-loan/`

The page should display the complete product information.

| Section       | Information                                   |
| ------------- | --------------------------------------------- |
| Introduction  | What the product is                           |
| Purpose       | What it finances                              |
| Target market | Who can apply                                 |
| Loan amount   | Approved borrowing limits                     |
| Repayment     | Duration and frequency                        |
| Interest      | Applicable calculation method and disclosures |
| Eligibility   | Customer qualification criteria               |
| Requirements  | Required documents                            |
| Benefits      | Approved product benefits                     |
| Process       | Application steps                             |
| Calculator    | Estimated repayment                           |
| FAQs          | Product-specific questions                    |
| Application   | Apply Now                                     |

The page should also provide links to related products.

## **3.5 Administrative product management**

The Product Manager should have a dedicated interface.

Example:

```
DASHBOARD
  PRODUCTS
    All Products
    Add Product
    Categories
    Product Requirements
    Product Fees
    Calculator Configuration
    Pending Approvals
    Archived Products
```

### **Product creation workflow**

1. Product Manager opens Products.
2. Selects Add Product.
3. Enters product name.
4. Selects category.
5. Enters product description.
6. Defines target customers.
7. Configures financing limits.
8. Configures repayment terms.
9. Adds eligibility requirements.
10. Adds required documents.
11. Configures fees and interest parameters.
12. Uploads product images.
13. Configures calculator availability.
14. Adds FAQs.
15. Saves the product as Draft.
16. Submits it for approval.
17. Authorised reviewer checks the information.
18. Reviewer approves or returns it for revision.
19. Authorised publisher publishes the product.
20. The product becomes visible on the public website.

### **Product editing workflow**

When a product is already published, editing should not automatically expose unapproved changes.

For material changes, maintain published and proposed versions.

For example, changing an interest rate should:

1. Create a proposed change.
2. Record the previous value.
3. Record the new value.
4. Record the reason for the change.
5. Submit the change for approval.
6. Require an authorised reviewer.
7. Publish the approved version.
8. Record the effective date.
9. Preserve the historical configuration.

This is especially important because calculator results must be based on the applicable approved product configuration.

## **3.6 Product lifecycle**

1. Draft
2. Pending Review
3. Approved
4. Published
5. Suspended or Archived

A suspended product should no longer accept new applications, although historical applications must retain their original product association and terms snapshot.

# **4. MODULE 03 – LOAN CALCULATOR AND FINANCIAL ESTIMATION ENGINE**

Core customer-facing functionality

## **4.1 Purpose**

The calculator allows prospective customers to estimate the cost of financing before submitting an enquiry.

It is an important customer engagement and conversion tool.

The calculator should be available in three places:

- Homepage.
- Individual product pages.
- Dedicated loan calculator page.

URL:

`/loan-calculator/`

## **4.2 Calculator interface**

The user should be able to:

1. Select a loan product.
2. Enter a loan amount.
3. Select repayment duration.
4. Select repayment frequency if supported.
5. Calculate the estimated repayment.
6. View the repayment breakdown.
7. Adjust the inputs.
8. Submit an enquiry using the selected configuration.

Example interface:

**Loan repayment estimator**

Loan product

Logbook Loan&#x20;

Loan amount

**KES 300,000**

KES 50,000

KES 1,000,000

Repayment period

12 months&#x20;

Illustrative calculation only – not a live Kitale Capital product quotation.

Estimated monthly repayment

# **KES —**

Principal

**KES 300,000**

Estimated interest

**To be calculated**

Applicable fees

**To be calculated**

**Total repayment**\
**KES —**

**Apply for this loan**

The above is a proposed interface illustration. Actual rates and amounts must be configured from approved product terms.

## **4.3 Calculator backend workflow**

When a customer submits the calculator:

1. Browser sends the selected product and inputs to Django.
2. Django retrieves the product.
3. Django verifies that the product is active.
4. Django retrieves its approved calculator configuration.
5. Django validates the requested amount.
6. Django validates the repayment period.
7. Django validates the repayment frequency.
8. Django determines the applicable calculation method.
9. Django calculates interest.
10. Django calculates applicable fees.
11. Django calculates total repayment.
12. Django generates a repayment schedule where applicable.
13. Django returns the calculated result.
14. HTMX updates the results section without a full-page reload.

The browser must never be trusted to provide the actual interest rate or fees.

## **4.4 Calculation configuration**

The system should support:

- Flat-rate interest.
- Reducing-balance interest.
- Fixed instalment repayment.
- Interest-only structures.
- Bullet repayment structures, where applicable.
- Different repayment frequencies.
- Fixed and percentage-based fees.
- Optional insurance or other charges.

Each product must have its own approved configuration.

## **4.5 Calculator to application workflow**

This is particularly important.

When a customer clicks Apply Now from the calculator:

The application form should automatically receive:

- Product.
- Requested amount.
- Repayment duration.
- Repayment frequency.
- Estimated instalment.
- Calculation reference.

The customer should not need to re-enter these details.

The backend should revalidate the selected product configuration when the application is submitted.

A calculation reference should be treated as an estimate snapshot, not a guarantee of loan approval or final contractual terms.

# **5. MODULE 04 – LOAN APPLICATION MANAGEMENT**

Primary customer acquisition and operations module

## **5.1 Purpose**

This module captures, records and manages prospective loan customers.

It should provide a complete application lifecycle from initial submission through administrative review and customer follow-up.

An important distinction:

**In the initial Kitale Capital release, an application is a lead/application enquiry record. It is not automatically a legally approved credit facility.**

Full underwriting, approval, agreements and disbursement can be added as a separate lending operations module once the relevant business and regulatory requirements are established.

## **5.2 Application channels**

The application system should accept submissions from:

1. Homepage Apply Now.
2. Product detail pages.
3. Dedicated application page.
4. Loan calculator.
5. Contact enquiry.
6. Branch-specific enquiry.
7. Staff-assisted walk-in registration.
8. Future WhatsApp and other approved integrations.

All submissions should be centralised in one application registry.

## **5.3 Application form structure**

The form should use a multi-step process.

### **Step 1: Product selection**

Fields:

- Product.
- Requested amount.
- Repayment period.
- Loan purpose.
- Preferred branch.

The product may be preselected when the application starts from a product detail page.

### **Step 2: Customer information**

Fields:

- First name.
- Middle name.
- Last name.
- Phone number.
- Email.
- County.
- Town.
- Residential address.

### **Step 3: Employment or business information**

The form must change according to the product and customer type.

**For salaried applicants:**

- Employer.
- Employment type.
- Job title.
- Monthly income.
- Employment duration.

**For business applicants:**

- Business name.
- Business type.
- Business location.
- Years in operation.
- Estimated revenue.

**For asset-backed applicants:**

- Asset type.
- Asset description.
- Ownership information.
- Relevant supporting details.

The platform should not ask every customer for every possible field.

### **Step 4: Supporting documents**

Document requirements should be product-specific.

Examples:

- Identification documents.
- Payslips.
- Bank statements.
- Business registration documents.
- Vehicle ownership documents.
- Property documents.

The system should distinguish documents required at initial enquiry from those required during a later formal application or assessment.

### **Step 5: Consent and declaration**

Capture:

- Privacy notice acknowledgement.
- Consent to be contacted.
- Accuracy declaration.
- Optional marketing preferences.

Marketing consent must be separate from consent or other lawful basis required to process the enquiry.

### **Step 6: Review and submission**

Display a summary of the submitted information.

Allow the customer to:

- Review details.
- Return to previous steps.
- Correct errors.
- Submit the application.

After successful submission, display the generated reference number.

## **5.4 Application submission workflow**

1. **Customer opens application form**

   Selects a product and preferred terms.
2. **Customer provides information**

   Completes personal, employment or business details.
3. **System validates information**

   Checks required fields, product limits and consent.
4. **Customer submits application**

   Django processes the submission in a database transaction.
5. **Customer record is associated**

   An existing customer is matched where appropriate, or a new prospect record is created.
6. **Unique application reference is generated**

   Example: `KC-APP-2026-000001`.
7. **Application is registered**

   Status becomes New or Received.
8. **Internal notification is generated**

   Relevant application staff are notified.
9. **Customer receives acknowledgement**

   Email or SMS, where configured.
10. **Application enters staff queue**

    An authorised officer reviews and takes ownership.

## **5.5 Application management dashboard**

The application dashboard should have the following sections:

```
APPLICATIONS
│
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
├── Archived
└── Application Reports
```

### **Application listing**

Each record should show:

| Column           | Description                  |
| ---------------- | ---------------------------- |
| Reference        | Unique application number    |
| Customer         | Applicant name               |
| Phone            | Contact number               |
| Product          | Selected financing product   |
| Amount           | Requested amount             |
| Branch           | Preferred or assigned branch |
| Status           | Current workflow status      |
| Assigned officer | Responsible staff member     |
| Date             | Submission date              |
| Action           | Open application             |

Support:

- Search.
- Filtering.
- Sorting.
- Pagination.
- Bulk assignment with permission.
- Export with permission.

## **5.6 Application details**

When staff open an application, they should see a complete profile.

**Overview tab**

- Reference number.
- Application date.
- Product.
- Requested amount.
- Repayment duration.
- Status.
- Assigned officer.
- Preferred branch.

**Customer details tab**

- Full name.
- Contact details.
- Location.
- Employment/business information.
- Existing customer association.

**Documents tab**

- Uploaded documents.
- Document type.
- Upload date.
- Verification status.
- Reviewer.
- Review comments.

**Activities tab**

- Application submitted.
- Application assigned.
- Customer contacted.
- Documents requested.
- Status changes.
- Staff notes.
- Follow-up history.

**Communications tab**

- Email history.
- SMS history.
- WhatsApp interactions where integrated.
- Customer responses.

**Internal notes tab**

- Staff observations.
- Follow-up instructions.
- Escalation comments.

Internal notes must never be exposed to customers.

## **5.7 Application assignment workflow**

1. New application enters the unassigned queue.
2. Application manager opens the record.
3. Selects an officer.
4. Optionally assigns a branch.
5. Enters assignment instructions.
6. Saves the assignment.
7. System records the assigned officer and timestamp.
8. Assigned officer receives an internal notification.
9. Application appears under My Applications.

Reassignment should preserve the previous assignment history.

## **5.8 Application status management**

Each status must have permitted transitions.

| Current status      | Possible next statuses                       |
| ------------------- | -------------------------------------------- |
| New                 | Contact Pending, Contacted, Withdrawn        |
| Contact Pending     | Contacted, Closed                            |
| Contacted           | Documents Requested, Under Review, Withdrawn |
| Documents Requested | Under Review, Contact Pending, Withdrawn     |
| Under Review        | Assessment, Referred, Closed                 |
| Assessment          | Approved, Declined, Referred                 |
| Approved            | Closed                                       |
| Declined            | Closed                                       |
| Withdrawn           | Closed                                       |

The precise transitions should be configurable and aligned with actual operational policies.

A staff member should not be able to change any application to any status arbitrarily.

For example:

- An Application Officer may update follow-up statuses.
- A reviewer may move an application into assessment.
- An authorised decision-maker may record a formal decision, where the lending workflow is approved and enabled.
- A marketing officer should not be able to approve a loan.

## **5.9 Customer follow-up workflow**

When an application requires further communication:

1. Officer opens the application.
2. Selects Add Follow-up.
3. Selects follow-up type.
4. Records the customer communication attempt.
5. Records the outcome.
6. Sets the next follow-up date if needed.
7. Saves the follow-up.
8. System creates an activity record.
9. Application dashboard updates.
10. Pending follow-ups appear in the officer's task list.

Follow-up outcomes may include:

- Customer reached.
- No answer.
- Wrong number.
- Customer requested a callback.
- Customer requested more information.
- Customer submitted additional documents.
- Customer not interested.
- Customer withdrew.

## **5.10 Application closure**

An application should only be closed when its operational process is complete.

The closing process should capture:

- Closing status.
- Closing reason.
- Closing officer.
- Closing date.
- Relevant remarks.

Closed applications should remain available for authorised historical reporting.

# **6. MODULE 05 – CUSTOMER RELATIONSHIP MANAGEMENT (CRM)**

Central business module

## **6.1 Purpose**

The CRM module maintains a central registry of all individuals and organisations that interact with Kitale Capital.

It is not simply a list of people who have applied for loans.

It should capture the complete relationship between Kitale Capital and each customer or prospective customer.

For example, one person may:

- Enquire about a personal loan.
- Apply for a check-off loan.
- Visit a branch.
- Submit a support ticket.
- Receive a follow-up SMS.
- Later enquire about another product.

All these interactions should be associated with one customer profile wherever identity matching can be established reliably.

## **6.2 Customer types**

Support:

| Customer type     | Description                                         |
| ----------------- | --------------------------------------------------- |
| Individual        | Ordinary individual customer                        |
| Salaried Employee | Employed applicant                                  |
| Business Owner    | Individual operating a business                     |
| Business          | Registered or unregistered business, as appropriate |
| Company           | Registered company                                  |
| Institution       | Educational or other institution                    |
| Organisation      | Other formal organisation                           |
| Property Owner    | Landlord or property owner                          |
| Tenant            | Tenant-related financing customer                   |
| Vehicle Owner     | Asset-backed financing customer                     |
| Farmer            | Agricultural financing customer                     |

A customer may have multiple characteristics. For example, an individual can also be a business owner and property owner.

Avoid treating these categories as mutually exclusive database identities.

## **6.3 Customer registration**

Customer records can originate from:

- Public loan applications.
- Contact enquiries.
- Branch enquiries.
- Staff-assisted registration.
- Support tickets.
- Approved future integrations.

### **Customer creation workflow**

1. A customer submits an application.
2. Django validates the customer information.
3. The customer matching service checks for possible existing records.
4. If a verified match exists, the submission is associated with the existing customer.
5. If no reliable match exists, a new customer/prospect record is created.
6. The system generates a customer number.
7. The application is linked to the customer.
8. Customer history becomes accessible to authorised staff.

Example:

```
Customer Number: KC-CUS-000001

Customer: John Kamau
Phone: 07XXXXXXXX
Email: john@example.com

Applications:
  KC-APP-2026-000001 – Personal Loan
  KC-APP-2026-000045 – Logbook Loan

Enquiries:
  KC-ENQ-2026-000012 – General enquiry

Support:
  KC-TKT-2026-000003 – Application follow-up
```

These are illustrative references.

## **6.4 Customer profile**

Every customer should have a detailed profile with the following sections.

**A. Personal information**

- Customer number.
- Full name.
- Phone number.
- Alternative phone.
- Email.
- County.
- Town.
- Address.
- Customer type.

**B. Business/employment information**

- Employer.
- Employment type.
- Business name.
- Business type.
- Business location.
- Relevant income information, where collected lawfully.

**C. Applications**

- All applications.
- Product applied for.
- Requested amount.
- Submission date.
- Status.
- Assigned officer.

**D. Enquiries**

- Contact enquiries.
- Product enquiries.
- Branch enquiries.
- General enquiries.

**E. Communications**

- Emails sent.
- SMS messages.
- WhatsApp messages, where integrated.
- Contact attempts.
- Customer responses.

**F. Support history**

- Support tickets.
- Complaints.
- Resolution history.

**G. Internal notes**

- Staff observations.
- Customer follow-up instructions.
- Relevant service history.

**H. Consent and preferences**

- Communication preferences.
- Marketing consent.
- Consent history.
- Relevant privacy notices.

Sensitive fields should be visible only to authorised roles.

## **6.5 Customer search and identification**

Search should support:

- Customer number.
- Name.
- Phone number.
- Email.
- Application reference.
- National ID, only where legitimately collected and appropriately protected.

Use exact or carefully controlled matching for customer identity.

For example, two people with the same name should never automatically become one customer record.

## **6.6 Customer management actions**

Authorised staff should be able to:

- Register customers.
- Edit customer details.
- View customer history.
- Add internal notes.
- Update contact information.
- Record communication preferences.
- View linked applications.
- View support records.
- View enquiry history.
- Record customer interactions.
- Flag duplicate candidates.
- Request customer record corrections.

Do not permit ordinary users to permanently delete records that are subject to legal retention requirements.

## **6.7 CRM end-to-end workflow**

1. Customer interacts with Kitale Capital.
2. System receives the customer information.
3. CRM matching service checks existing records.
4. Customer record is created or matched.
5. New interaction is linked to the customer.
6. Relevant staff receive the assigned task.
7. Staff update the customer relationship history.
8. Future interactions use the same customer record where appropriate.

## **6.8 CRM automation**

Future-ready automation should support:

- Automatic customer creation from applications.
- Automatic linking of enquiries.
- Follow-up reminders.
- Customer interaction history.
- Customer segmentation.
- Product interest tracking.
- Communication preferences.
- Customer retention reporting.

Do not automatically send marketing messages merely because someone has submitted an application.

# **7. MODULE 06 – BRANCH MANAGEMENT AND BRANCH OPERATIONS**

Business operations module

## **7.1 Purpose**

This module manages Kitale Capital's physical branch network.

It serves two purposes:

1. Helping customers discover and contact physical branches.
2. Providing internal administrators with branch management and operational oversight.

## **7.2 Public branch directory**

URL:

`/branches/`

Customers should be able to browse all active branches.

Each branch card should display:

- Branch name.
- Town.
- County.
- Physical address.
- Telephone number.
- Email.
- Operating hours.
- Branch image.
- Directions.
- Contact branch CTA.

### **Search and filtering**

Support:

- Search by branch name.
- Search by town.
- Filter by county.
- Filter by operational status.
- View all branches.
- View branch details.

### **Individual branch pages**

URL:

`/branches/<slug>/`

A branch detail page should contain:

- Branch overview.
- Address.
- Telephone.
- Email.
- Operating hours.
- Location map.
- Directions.
- Services available.
- Branch manager contact, where authorised.
- Branch-specific enquiry form.

## **7.3 Administrative branch management**

Dashboard:

```
BRANCH MANAGEMENT
│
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

### **Branch creation workflow**

1. Administrator opens Branch Management.
2. Selects Add Branch.
3. Enters branch name.
4. Generates or enters branch code.
5. Enters county and town.
6. Enters physical address.
7. Adds contact information.
8. Sets operating hours.
9. Adds coordinates.
10. Uploads branch image.
11. Assigns a branch manager.
12. Saves the branch.
13. Reviews and activates it.
14. The branch appears in the public directory.

## **7.4 Branch assignment**

Applications and enquiries may be associated with:

- Customer-selected branch.
- Branch handling the enquiry.
- Branch receiving the application.
- Branch responsible for follow-up.

These should be separate fields where operationally necessary.

For example, a customer may select Kitale Branch but the application may be assigned to an officer at another location.

## **7.5 Branch manager dashboard**

A branch manager should be able to see:

- Applications associated with the branch.
- New enquiries.
- Pending follow-ups.
- Assigned staff.
- Support tickets assigned to the branch.
- Branch-specific activity.
- Performance reports.

Branch managers should not automatically have access to every branch's customer information.

## **7.6 Branch operational workflow**

```
Customer selects branch
        |
        v
Application/enquiry submitted
        |
        v
Branch association recorded
        |
        v
Record enters appropriate queue
        |
        v
Branch manager/officer reviews
        |
        v
Officer assigned
        |
        v
Customer contacted
        |
        v
Follow-up and resolution
        |
        v
Branch activity updated
```

## **7.7 Branch reporting**

Reports should include:

- Applications by branch.
- Enquiries by branch.
- Applications by product and branch.
- Follow-up performance.
- Open support tickets.
- Application status distribution.
- Staff workload.

Reports must distinguish between application volume, successful follow-up and actual credit approvals if the lending module is introduced later.

# **8. MODULE 07 – CUSTOMER SUPPORT AND TICKET MANAGEMENT**

Customer service module

## **8.1 Purpose**

This module manages customer support requests, complaints, questions and service-related issues.

It should be separate from ordinary loan applications.

For example:

- A person asking about a loan is an enquiry.
- A person reporting a problem with an existing application is a support case.
- A person making a formal complaint should be handled through a controlled complaints process.

All may be associated with the same CRM customer record.

## **8.2 Public support channels**

The public website should provide:

- Telephone support.
- Email support.
- Contact form.
- Support ticket submission.
- Branch contacts.
- WhatsApp contact, if officially configured.
- Frequently asked questions.

Provide a central Customer Support page.

URL:

`/support/`

## **8.3 Support ticket submission**

The customer should provide:

- Name.
- Phone number.
- Email, where available.
- Support category.
- Subject.
- Message.
- Related application reference, where applicable.
- Preferred contact method.
- Supporting attachment, if necessary.

Support categories:

- Application enquiry.
- Application status.
- Product information.
- Repayment enquiry.
- Branch assistance.
- Technical issue.
- Complaint.
- Other.

## **8.4 Ticket reference generation**

Every support ticket receives a unique reference.

Example:

`KC-TKT-2026-000001`

The customer should receive this reference immediately after successful submission.

## **8.5 Support ticket lifecycle**

1. Customer submits support request.
2. System validates the information.
3. Ticket is registered and assigned a reference.
4. Customer receives acknowledgement.
5. Ticket enters the support queue.
6. Support officer reviews the issue.
7. Officer responds or escalates the ticket.
8. Customer may provide additional information.
9. Officer resolves the issue.
10. Customer receives resolution communication.
11. Ticket is closed and retained for reporting.

## **8.6 Ticket statuses**

| Status            | Meaning                                    |
| ----------------- | ------------------------------------------ |
| Open              | Newly submitted                            |
| Assigned          | Officer allocated                          |
| In Progress       | Being handled                              |
| Awaiting Customer | More information needed                    |
| Escalated         | Referred to another team                   |
| Resolved          | Issue addressed                            |
| Closed            | Case formally closed                       |
| Reopened          | Customer or staff reports unresolved issue |

## **8.7 Ticket management dashboard**

The dashboard should show:

- Ticket reference.
- Customer.
- Category.
- Subject.
- Priority.
- Assigned officer.
- Branch.
- Status.
- Submission date.
- Last activity.

Support staff should be able to:

1. Open a ticket.
2. Review the customer information.
3. View related applications.
4. Assign an officer.
5. Set priority.
6. Respond to the customer.
7. Add internal notes.
8. Request more information.
9. Escalate the ticket.
10. Resolve the issue.
11. Close the ticket.

## **8.8 Ticket conversations**

Each ticket should have a conversation thread.

Separate:

- Public customer messages.
- Staff responses.
- Internal notes.

For example:

```
Ticket: KC-TKT-2026-000001

Customer:
I submitted an application but have not
received a confirmation message.

Support Officer:
We have located your application and
confirmed that it was received.

Internal Note:
SMS provider delivery log to be checked.
```

The internal note must not be visible to the customer.

## **8.9 Complaints management**

Formal complaints should have additional fields:

- Complaint category.
- Date received.
- Customer reference.
- Responsible department.
- Complaint officer.
- Investigation details.
- Resolution.
- Escalation history.
- Resolution date.
- Customer notification.
- Reopening status.

A complaint should not be silently closed by the officer responsible for investigating it if company policy requires independent review.

## **8.10 Service-level management**

Configure support targets such as:

- Initial acknowledgement target.
- First-response target.
- Resolution target.
- Escalation target.

These should be configurable by ticket category and priority.

Display overdue tickets and pending actions in the dashboard.

# **9. MODULE 08 – CONTACT ENQUIRY MANAGEMENT**

## **9.1 Purpose**

The contact module captures general enquiries that do not necessarily require a formal support ticket or loan application.

Examples:

- A visitor wants company information.
- A business wants to discuss a partnership.
- A customer wants to know which branch to visit.
- A visitor wants information about financing.
- A person wants to contact management.

## **9.2 Contact form**

URL:

`/contact/`

Fields:

- Full name.
- Phone.
- Email.
- Enquiry category.
- Subject.
- Message.
- Preferred branch.
- Preferred response method.
- Privacy acknowledgement.

## **9.3 Enquiry management dashboard**

Dashboard:

```
CONTACT ENQUIRIES
│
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

## **9.4 Enquiry workflow**

1. Visitor submits contact form.
2. Django validates the data.
3. ContactEnquiry record is created.
4. Unique enquiry reference is generated.
5. Potential customer is matched or registered in CRM where appropriate.
6. Enquiry is routed to the relevant department.
7. Internal notification is generated.
8. Officer reviews the enquiry.
9. Officer responds.
10. Response and communication history are recorded.
11. Enquiry is marked resolved.
12. Enquiry remains available for reporting.

## **9.5 Difference between enquiries, applications and support tickets**

These three modules should be separate.

| Feature           | Contact enquiry       | Loan application               | Support ticket     |
| ----------------- | --------------------- | ------------------------------ | ------------------ |
| Primary purpose   | General communication | Financing interest/application | Resolve an issue   |
| Product selection | Optional              | Required                       | Optional           |
| Financial details | Usually minimal       | Product-dependent              | Only when relevant |
| Reference number  | Yes                   | Yes                            | Yes                |
| Assigned officer  | Yes                   | Yes                            | Yes                |
| Follow-up         | Yes                   | Yes                            | Yes                |
| Document uploads  | Optional              | Product-dependent              | Optional           |
| Workflow          | Enquiry resolution    | Application handling           | Issue resolution   |

All three should connect to CRM.

# **10. MODULE 09 – CONTENT MANAGEMENT SYSTEM (CMS)**

Website administration module

## **10.1 Purpose**

The CMS enables authorised Kitale Capital staff to manage all public website content without requiring programming knowledge.

It should be a dedicated section of the custom dashboard.

## **10.2 CMS modules**

```
CONTENT MANAGEMENT
│
├── Pages
├── Homepage Sections
├── Banners
├── Navigation Menus
├── Loan Product Content
├── FAQs
├── Blog Articles
├── Categories
├── Tags
├── Testimonials
├── Resources
├── Media Library
├── Legal Documents
└── SEO Management
```

## **10.3 Page management**

The page manager should support:

- Creating pages.
- Editing pages.
- Deleting or archiving pages.
- Drafting.
- Previewing.
- Publishing.
- Unpublishing.
- Scheduling publication where supported.
- Managing URL slugs.
- Managing SEO metadata.

### **Page creation workflow**

1. Content editor selects Pages.
2. Clicks Create Page.
3. Enters page title.
4. System generates a suggested slug.
5. Editor adds content.
6. Editor uploads images.
7. Editor configures sections.
8. Editor enters SEO metadata.
9. Saves as Draft.
10. Previews the page.
11. Submits for review.
12. Publisher approves and publishes.
13. Page becomes publicly available.

## **10.4 Homepage section manager**

This should be a distinct CMS interface.

Administrators should be able to configure:

- Hero.
- Featured products.
- About section.
- Benefits.
- How it works.
- Calculator promotion.
- Featured branches.
- Testimonials.
- Latest resources.
- FAQs.
- CTA banners.

Each section should have:

- Section name.
- Heading.
- Subheading.
- Description.
- Images.
- Buttons.
- Display status.
- Display order.
- Background style.
- Content configuration.

The order should be adjustable without editing HTML templates.

## **10.5 Banner management**

Support:

- Desktop image.
- Mobile image.
- Heading.
- Description.
- CTA label.
- CTA URL.
- Start date.
- End date.
- Display order.
- Active status.

A banner should automatically stop displaying after its end date.

Do not allow expired promotional messages to remain visible because someone forgot to remove them manually.

## **10.6 Media library**

Provide a central image and document library for authorised content editors.

Features:

- Upload.
- Search.
- Filter by media type.
- Preview.
- Rename.
- Add alt text.
- View file size.
- View upload date.
- Select media for pages and banners.

Customer documents must not be placed in the public CMS media library.

## **10.7 Publishing permissions**

Recommended workflow:

```
Content Editor
      |
      v
Create / Edit Content
      |
      v
Save as Draft
      |
      v
Submit for Review
      |
      v
Website Manager
      |
      +---- Return for Revision
      |
      v
Approve
      |
      v
Publish
      |
      v
Public Website
```

Financial product information should additionally pass through the product approval workflow.

# **11. MODULE 10 – FAQ MANAGEMENT**

## **11.1 Purpose**

The FAQ module allows Kitale Capital to maintain a central knowledge base for customers.

It reduces repetitive enquiries and helps visitors understand the products and application process.

## **11.2 Public functionality**

URL:

`/faqs/`

Customers should be able to:

- Browse all questions.
- Search by keyword.
- Browse by category.
- Expand answers.
- Access related products.
- Open contact support where an answer is insufficient.

## **11.3 FAQ categories**

- General.
- Loan Products.
- Eligibility.
- Application Process.
- Required Documents.
- Interest and Charges.
- Repayment.
- Branches.
- Customer Support.
- Privacy.

## **11.4 Administrative functionality**

Administrators can:

- Create FAQs.
- Edit questions.
- Edit answers.
- Assign categories.
- Link FAQs to products.
- Feature questions.
- Change display order.
- Publish or unpublish.
- Archive obsolete FAQs.

## **11.5 FAQ workflow**

1. Administrator creates a question.
2. Enters the answer.
3. Selects a category.
4. Optionally links a product.
5. Saves the FAQ.
6. Authorised reviewer checks the response.
7. FAQ is published.
8. Public FAQ page retrieves the published record.

FAQ answers concerning financial terms must match approved product information.

# **12. MODULE 11 – BLOG, RESOURCES AND FINANCIAL EDUCATION**

## **12.1 Purpose**

This module provides educational and corporate content.

It should help Kitale Capital:

- Improve search visibility.
- Educate prospective customers.
- Explain financing products.
- Build corporate credibility.
- Communicate company announcements.
- Publish financial literacy content.

## **12.2 Content categories**

Suggested categories:

| Category           | Example topics                       |
| ------------------ | ------------------------------------ |
| Personal Finance   | Managing personal finances           |
| Business Finance   | Accessing business capital           |
| Entrepreneurship   | Growing small businesses             |
| Agriculture        | Financing agricultural activities    |
| Asset Financing    | Understanding asset-backed financing |
| Financial Literacy | Borrowing and repayment education    |
| Company News       | Corporate announcements              |
| Customer Education | Application and support guides       |

## **12.3 Article functionality**

Each article should support:

- Title.
- Slug.
- Introduction.
- Main content.
- Featured image.
- Author.
- Category.
- Tags.
- Publication date.
- SEO metadata.
- Related products.
- Related articles.
- Social sharing metadata.

## **12.4 Editorial workflow**

```
Author creates article
        |
        v
Save as Draft
        |
        v
Submit for Review
        |
        v
Editor reviews content
        |
        +---- Return for edits
        |
        v
Approve article
        |
        v
Publish or schedule
        |
        v
Public Resources page
```

## **12.5 Article reporting**

Track:

- Article views.
- Popular articles.
- Traffic sources, where analytics are configured.
- Related product clicks.
- CTA interactions.

Avoid collecting unnecessary personal browsing data.

# **13. MODULE 12 – NOTIFICATION AND COMMUNICATION MANAGEMENT**

Cross-platform module

## **13.1 Purpose**

The notification module controls communications between Kitale Capital and customers, as well as internal notifications between staff members.

It should be a central communication service used by the application, CRM, support, branches and marketing modules.

Do not implement separate, unrelated email and SMS functions inside every Django application.

Instead, develop a reusable notification engine.

## **13.2 Supported communication channels**

| Channel                   | Purpose                                        |
| ------------------------- | ---------------------------------------------- |
| Email                     | Formal customer and staff communication        |
| SMS                       | Short notifications and reference numbers      |
| WhatsApp                  | Customer engagement and approved notifications |
| Dashboard notifications   | Internal staff alerts                          |
| Future push notifications | Customer portal and mobile application         |

Each channel should be independently configurable.

## **13.3 Notification events**

The system should generate notifications for events such as:

**Application events**

- Application received.
- Application assigned.
- Application reassigned.
- Customer contacted.
- Additional documents requested.
- Application status updated.
- Application closed.

**Support events**

- Ticket created.
- Ticket assigned.
- Support response received.
- Ticket escalated.
- Ticket resolved.

**Customer events**

- New customer registered.
- Customer information updated, where notification is appropriate.
- Follow-up reminder.
- Communication preference changes.

**Administrative events**

- New application received.
- New contact enquiry.
- New support ticket.
- Overdue follow-up.
- Unassigned application.
- Failed notification delivery.
- Important product change pending approval.

## **13.4 Notification template management**

Administrators should manage reusable templates.

Example:

**Application acknowledgement – SMS**

Template preview

Thank you for contacting Kitale Capital. Your application has been received.

Reference: KC-APP-2026-000001.

Our team will contact you regarding the next steps. Submission does not guarantee approval.

Available dynamic variables

- `{{ customer_name }}`
- `{{ application_reference }}`
- `{{ product_name }}`
- `{{ support_phone }}`

The template manager should support:

- Template name.
- Notification event.
- Channel.
- Subject.
- Message body.
- Available variables.
- Active/inactive status.
- Language, if multilingual functionality is introduced.

Validate template variables before activation.

## **13.5 Notification processing workflow**

When an application is submitted:

1. Django saves the application.
2. Application service generates an application event.
3. Notification service receives the event.
4. Notification service retrieves the appropriate template.
5. It checks customer communication preferences and applicable legal requirements.
6. It prepares the message.
7. It selects the configured delivery provider.
8. It attempts delivery.
9. Provider response is recorded.
10. Delivery status is updated when a provider callback is available.
11. Failed delivery is logged.
12. An authorised process can retry the delivery.

The application must remain successfully registered even if an SMS or email provider is unavailable.

This is important: communication failure must not undo a successful application submission.

## **13.6 Notification statuses**

- Pending.
- Processing.
- Sent.
- Delivered, where confirmed.
- Failed.
- Retrying.
- Cancelled.

Distinguish between a provider accepting a message and the message actually being delivered.

## **13.7 Internal notification centre**

Every staff member should have a notification area in the dashboard.

Examples:

- You have been assigned a new application.
- A new support ticket has been assigned to you.
- A follow-up is due today.
- A customer has submitted additional information.
- A product is awaiting your approval.

Features:

- Unread notification count.
- Notification list.
- Read/unread status.
- Notification date.
- Related record link.
- Mark as read.
- Mark all as read.

## **13.8 SMS integration**

Develop an abstract SMS service.

Example architecture:

```
Django Notification Service
          |
          v
      SMS Interface
          |
          +---- Africa's Talking
          |
          +---- Other Provider
          |
          +---- Future Safaricom Integration
```

Provider-specific credentials must be stored securely.

The system should record provider responses and delivery receipts where supported.

## **13.9 WhatsApp Business integration**

WhatsApp should be implemented through an approved WhatsApp Business Platform integration.

Potential workflows:

- Application acknowledgement.
- Customer enquiries.
- Customer support conversations.
- Branch information.
- Follow-up messages.
- Approved template notifications.

The system should include:

- Webhook verification.
- Incoming message handling.
- Outgoing message handling.
- Message logs.
- Delivery status updates.
- Template management.
- Opt-in and communication preferences.
- Conversation association with CRM.

Do not assume that a WhatsApp notification template can be used for every kind of message. Follow the applicable Meta messaging policies.

# **14. MODULE 13 – FOLLOW-UP AND TASK MANAGEMENT**

## **14.1 Purpose**

This module ensures that prospective customers are not forgotten after submitting applications or enquiries.

It provides a structured way for staff to manage outstanding actions.

It should be connected to applications, CRM, contact enquiries and support tickets.

## **14.2 Task types**

- Call customer.
- Send application information.
- Request documents.
- Verify contact details.
- Follow up on documents.
- Respond to enquiry.
- Contact branch.
- Escalate application.
- Follow up on customer complaint.
- General administrative task.

## **14.3 Task creation**

Tasks may be created:

1. Automatically from application events.
2. Automatically from ticket events.
3. Manually by staff.
4. By managers assigning work.
5. Through future workflow automation.

## **14.4 Task model information**

Each task should contain:

- Task reference.
- Title.
- Description.
- Task type.
- Related customer.
- Related application.
- Related enquiry or ticket.
- Assigned staff.
- Priority.
- Due date.
- Status.
- Created by.
- Completed date.

## **14.5 Task workflow**

1. Application officer reviews an application.
2. Officer identifies an action that must be completed.
3. Officer creates a task.
4. Selects the responsible person.
5. Sets priority and due date.
6. Task appears in the assigned officer's dashboard.
7. Officer performs the action.
8. Officer records the outcome.
9. Officer marks the task completed or schedules another action.
10. The related application or enquiry activity history is updated.

## **14.6 Task statuses**

- Pending.
- In Progress.
- Awaiting Response.
- Completed.
- Cancelled.
- Overdue.

## **14.7 Personal staff dashboard**

Every staff member should have a My Tasks section.

Display:

- Tasks due today.
- Overdue tasks.
- Upcoming tasks.
- High-priority tasks.
- Completed tasks.
- Related customer/application.

Managers should be able to monitor team workloads and reassign tasks where authorised.

# **15. MODULE 14 – STAFF, USER AND ROLE MANAGEMENT**

System administration module

## **15.1 Purpose**

This module controls who can access Kitale Capital's internal system and what they are permitted to do.

It must provide secure staff account management and granular permissions.

## **15.2 User management**

Administrators should be able to:

- Create staff accounts.
- Edit staff profiles.
- Assign departments.
- Assign branches.
- Assign roles.
- Activate accounts.
- Deactivate accounts.
- Reset passwords.
- Force password changes.
- View last login.
- Revoke sessions.
- View staff activity.

Staff accounts should use individual login credentials. Shared staff accounts should not be permitted.

## **15.3 Recommended roles**

| Role                     | Main responsibility                    |
| ------------------------ | -------------------------------------- |
| Super Administrator      | Overall system control                 |
| System Administrator     | Technical configuration                |
| Website Manager          | Website and CMS management             |
| Content Editor           | Public content creation                |
| Marketing Manager        | Marketing and campaigns                |
| Product Manager          | Financial product configuration        |
| Product Reviewer         | Review and approval of product changes |
| Application Manager      | Application distribution and oversight |
| Application Officer      | Customer application follow-up         |
| Branch Manager           | Branch operations                      |
| Customer Support Officer | Support tickets and enquiries          |
| Complaints Officer       | Formal complaint handling              |
| Reports Officer          | Business reporting                     |

Roles should be configurable rather than permanently hardcoded.

## **15.4 Permission management**

Use a combination of:

- Django permissions.
- Django Groups.
- Custom permission checks.
- Branch-level queryset restrictions.
- Object-level access rules where necessary.

Example:

| Action                        | Product Manager      | Application Officer | Marketing |
| ----------------------------- | -------------------- | ------------------- | --------- |
| View products                 | Yes                  | Yes                 | Yes       |
| Create products               | Yes                  | No                  | No        |
| Change interest configuration | With approval        | No                  | No        |
| Publish product               | Authorised publisher | No                  | No        |
| View applications             | Restricted if needed | Assigned records    | No        |
| Update application status     | No                   | Permitted statuses  | No        |
| Edit website pages            | No                   | No                  | Yes       |
| Manage banners                | If authorised        | No                  | Yes       |

Permissions must be enforced in the backend, not just in the interface.

## **15.5 Staff account creation workflow**

1. Super Administrator opens Staff Management.
2. Selects Add Staff.
3. Enters staff details.
4. Enters official email.
5. Assigns department.
6. Assigns branch if applicable.
7. Assigns role.
8. System creates an account.
9. Staff receives a secure account activation invitation.
10. Staff sets a password.
11. Staff completes login.
12. Account activity is logged.

## **15.6 Staff lifecycle**

Support:

- Pending invitation.
- Active.
- Suspended.
- Deactivated.

Deactivating a staff member must not delete their historical actions, assignments or audit records.

When staff leave the organisation, reassign outstanding tasks and records.

# **16. MODULE 15 – REPORTING, ANALYTICS AND BUSINESS INTELLIGENCE**

Management and decision-support module

## **16.1 Purpose**

The reporting module provides Kitale Capital management with an overview of website activity, customer acquisition, product interest, application performance, branch performance and customer service operations.

It should provide real operational information from MySQL.

It must not rely on hardcoded numbers or manually maintained dashboard statistics.

## **16.2 Main dashboard**

The main dashboard should show:

Total applications

# **—**

Live database metric

New enquiries

# **—**

Selected reporting period

Pending follow-ups

# **—**

Outstanding staff tasks

Open support tickets

# **—**

Unresolved customer issues

The dashes are intentional placeholders, not fabricated business statistics.

Additional widgets:

- Applications by status.
- Applications by product.
- Applications by branch.
- Monthly enquiry trends.
- Customer acquisition sources.
- Support ticket trends.
- Staff workload.
- Follow-up completion.

## **16.3 Application reports**

Provide:

- All applications.
- Applications by date.
- Applications by product.
- Applications by branch.
- Applications by status.
- Applications by assigned officer.
- Applications by customer type.
- Applications by source.
- Applications awaiting follow-up.

Filtering should include date ranges, product, branch, status and assigned officer.

## **16.4 Product reports**

Provide:

- Most enquired-about products.
- Most applied-for products.
- Product enquiry trends.
- Application conversion.
- Product interest by branch.
- Product interest by customer category.

Clearly distinguish enquiries, applications and actual approved loans.

## **16.5 Branch reports**

Provide:

- Applications by branch.
- Enquiries by branch.
- Support tickets by branch.
- Follow-ups by branch.
- Staff workload.
- Application status distribution.

## **16.6 Customer reports**

Provide:

- New customers.
- Returning customers.
- Customers by type.
- Customers by county.
- Customers by product interest.
- Customer enquiry history.

Use appropriate aggregation and data masking.

## **16.7 Support reports**

Provide:

- Total tickets.
- Open tickets.
- Resolved tickets.
- Overdue tickets.
- Tickets by category.
- Tickets by priority.
- Tickets by branch.
- Average first-response time.
- Average resolution time.

## **16.8 Marketing reports**

Where analytics tracking is configured:

- Website visits.
- Landing page performance.
- Product page views.
- Calculator usage.
- Application form starts.
- Application submissions.
- Contact form submissions.
- CTA clicks.
- Traffic sources.

The system should be able to connect a customer application to its acquisition source where this can be collected lawfully and reliably.

## **16.9 Export functionality**

Reports should support:

- CSV.
- Excel.
- PDF.

Export controls should respect the same permissions as the underlying records.

Sensitive personal and financial information should not be included in general marketing exports.

## **16.10 Report generation workflow**

1. User opens Reports.
2. Selects report type.
3. Selects date range.
4. Selects filters.
5. Clicks Generate.
6. Django validates access permissions.
7. Django retrieves and aggregates the records.
8. Report results are displayed.
9. User can export the report if authorised.
10. Export action is logged.

# **17. MODULE 16 – CUSTOMER TESTIMONIALS AND CORPORATE TRUST**

## **17.1 Purpose**

This module manages customer feedback and approved corporate trust content displayed on the public website.

It should not publish fabricated reviews or testimonials.

## **17.2 Testimonial management**

Fields:

- Customer display name.
- Testimonial text.
- Product associated, optional.
- Customer image, optional.
- Rating, if genuinely collected.
- Consent/authorisation record.
- Approval status.
- Publication date.

## **17.3 Workflow**

1. Customer provides feedback.
2. Kitale Capital obtains appropriate permission for publication.
3. Authorised staff create the testimonial record.
4. Reviewer verifies the source and permission.
5. Testimonial is approved.
6. It is published on the website.
7. It can be unpublished if permission is withdrawn or the content becomes inaccurate.

The testimonial module should also support corporate achievements, approved certifications and verified company information.

# **18. MODULE 17 – MARKETING, CAMPAIGNS AND NEWSLETTER MANAGEMENT**

## **18.1 Purpose**

This module manages promotional content and marketing campaigns.

It should be separate from the product management module because a campaign promotes a product or message, whereas a product defines the actual financing terms.

## **18.2 Campaign management**

Campaign fields:

- Campaign name.
- Campaign description.
- Associated product.
- Campaign image.
- Start date.
- End date.
- Landing page.
- CTA.
- Target audience.
- Campaign status.
- Approval status.

## **18.3 Promotional campaign workflow**

1. Marketing Manager creates a campaign.
2. Selects the associated product or corporate message.
3. Uploads creative material.
4. Enters approved promotional wording.
5. Sets campaign period.
6. Configures landing page.
7. Submits for approval.
8. Authorised reviewer checks the material.
9. Campaign is published.
10. Campaign ends automatically on its configured end date.

Promotional materials must not introduce financial terms inconsistent with the approved product configuration.

## **18.4 Newsletter management**

The newsletter module should support:

- Subscriber registration.
- Email validation.
- Double opt-in, where appropriate.
- Subscription preferences.
- Unsubscribe.
- Subscriber segmentation.
- Campaign content.
- Delivery logging.

The system must maintain an unsubscribe/suppression record so that an unsubscribed customer is not accidentally added back to marketing campaigns.

# **19. MODULE 18 – SEO AND SEARCH ENGINE MANAGEMENT**

## **19.1 Purpose**

This module controls how Kitale Capital's website appears in search engines.

It should provide page-level SEO management and automatic technical SEO functionality.

## **19.2 SEO management interface**

Each public page should have:

- SEO title.
- Meta description.
- URL slug.
- Canonical URL.
- Social sharing image.
- Open Graph title.
- Open Graph description.
- Robots indexing settings.

## **19.3 Technical SEO functionality**

Automatically generate:

- XML sitemap.
- Robots.txt.
- Canonical URLs.
- Breadcrumb structured data.
- Organization structured data.
- Article structured data.
- Applicable branch structured data.
- Product page metadata.

## **19.4 Sitemap workflow**

1. Administrator publishes a page.
2. Django marks it as publicly available.
3. Sitemap generator includes the page if eligible.
4. Search engines can retrieve it from `/sitemap.xml`.
5. When the page is unpublished, the sitemap excludes it.

Exclude:

- Dashboard pages.
- Login pages.
- Private application records.
- Customer-specific pages.
- Draft content.
- Private documents.

# **20. MODULE 19 – SYSTEM CONFIGURATION AND GENERAL SETTINGS**

Super administrator module

## **20.1 Purpose**

This module centralises all system-wide configurations.

Avoid hardcoding operational settings in Python source files.

## **20.2 General settings**

Manage:

- Company name.
- Logo.
- Favicon.
- Tagline.
- Company address.
- Company telephone.
- Company email.
- Currency.
- Country.
- Timezone.
- Default language.
- Website maintenance mode.
- Default support contact.

## **20.3 Financial configuration**

Manage approved defaults and product-specific configuration for:

- Currency.
- Display precision.
- Interest calculation conventions.
- Repayment frequencies.
- Supported fee types.
- Financial rounding rules.

Product-specific financial terms should remain under the controlled product approval workflow.

## **20.4 Reference number configuration**

Configure reference formats for:

- Customers.
- Applications.
- Contact enquiries.
- Support tickets.
- Tasks.
- Branches.

Example:

```
KC-CUS-2026-000001
KC-APP-2026-000001
KC-ENQ-2026-000001
KC-TKT-2026-000001
KC-TSK-2026-000001
KC-BRN-0001
```

Reference generation must be concurrency-safe.

## **20.5 Integration settings**

Manage:

- SMTP configuration.
- SMS provider.
- WhatsApp configuration.
- Maps provider.
- Analytics identifiers.
- Future payment integrations.

Secrets should be stored in secure environment variables or an appropriate secrets-management system, not exposed in normal dashboard responses.

## **20.6 Maintenance mode**

An authorised administrator should be able to enable maintenance mode.

During maintenance:

- Public visitors see a branded maintenance page.
- Administrators with appropriate permissions can access the system.
- Critical administrative operations are not accidentally disabled.
- Search engines receive an appropriate temporary response where possible.

# **21. MODULE 20 – AUDIT TRAIL AND SYSTEM ACTIVITY MONITORING**

## **21.1 Purpose**

The audit module maintains a record of important actions performed in the system.

It is essential for accountability, operational oversight and investigating incidents.

## **21.2 Events to record**

**Staff activity**

- Login.
- Logout.
- Failed login.
- Password changes.
- Account activation.
- Account suspension.

**Business activity**

- Customer creation.
- Customer updates.
- Application creation.
- Application assignment.
- Application status changes.
- Document access.
- Support ticket changes.
- Branch updates.

**Financial product activity**

- Product creation.
- Interest configuration changes.
- Fee changes.
- Product approval.
- Product publication.
- Product suspension.

**System activity**

- Permission changes.
- User role changes.
- Integration configuration changes.
- Security setting changes.
- Backup and deployment events where available.

## **21.3 Audit record structure**

```
Audit Reference: KC-AUD-000001

User: Application Officer
Action: Application Status Changed

Record:
KC-APP-2026-000001

Previous Status:
Contact Pending

New Status:
Documents Requested

Date:
17 December 2026

IP Address:
Recorded where appropriate
```

## **21.4 Audit workflow**

1. A user performs a sensitive action.
2. Django checks permissions.
3. The operation is executed.
4. The audit service records the action.
5. The audit record is associated with the user and affected object.
6. Authorised auditors can retrieve the history.
7. Audit records are protected from ordinary staff modification.

Avoid logging passwords, authentication tokens, complete identity documents or unnecessary sensitive data.

# **22. MODULE 21 – DOCUMENT AND FILE MANAGEMENT**

## **22.1 Purpose**

This module manages all files uploaded to Kitale Capital.

There are two distinct types of storage:

1. Public website media.
2. Private operational documents.

These must never be treated as the same storage category.

## **22.2 Public media**

Examples:

- Logos.
- Product photographs.
- Branch images.
- Blog images.
- Corporate banners.
- Public documents.

Public media can be served through configured static or media URLs.

## **22.3 Private customer documents**

Examples:

- Identification documents.
- Payslips.
- Bank statements.
- Business registration documents.
- Vehicle ownership documents.
- Property documents.

These must be stored outside public web access.

## **22.4 Document management functionality**

Staff should be able to:

- View authorised documents.
- Upload supporting documents.
- Assign document categories.
- Record verification status.
- Add reviewer comments.
- Request replacement documents.
- Mark documents as accepted or rejected.
- Track upload history.

## **22.5 Document lifecycle**

```
Document requested
       |
       v
Customer uploads file
       |
       v
File validation
       |
       v
Private storage
       |
       v
Application association
       |
       v
Staff review
       |
       +---- Rejected / Replacement requested
       |              |
       |              v
       |       Customer uploads replacement
       |
       v
Accepted
       |
       v
Retained according to approved policy
       |
       v
Eligible archival or secure deletion
```

## **22.6 Security requirements**

- Restrict file extensions.
- Verify actual MIME types.
- Apply file size limits.
- Use generated storage filenames.
- Prevent executable uploads.
- Use malware scanning where possible.
- Protect file downloads through Django permission checks.
- Log access to sensitive files.
- Define retention periods.

# **23. MODULE 22 – FULL UNDERWRITING AND LOAN MANAGEMENT (FUTURE EXPANSION)**

Separate future business module

This module goes beyond the initial corporate website and lead-management functionality.

It should only be activated once Kitale Capital has established its actual lending operations, approved policies, legal arrangements and applicable regulatory requirements.

The architecture should nevertheless anticipate it.

## **23.1 Credit assessment**

Potential functionality:

- Customer verification.
- KYC checks.
- Employment verification.
- Income assessment.
- Business assessment.
- Existing obligations assessment.
- Affordability calculations.
- Collateral assessment.
- Risk scoring.
- Credit assessment reports.

## **23.2 Underwriting workflow**

```
Application
    |
    v
Identity and document verification
    |
    v
Eligibility assessment
    |
    v
Income and affordability assessment
    |
    v
Credit risk assessment
    |
    v
Underwriting review
    |
    +---- More information required
    |
    +---- Declined
    |
    v
Approval authority
    |
    v
Approved terms
    |
    v
Customer acceptance
    |
    v
Loan agreement
    |
    v
Disbursement
```

Each decision must be recorded, attributed to an authorised person or approved automated rule, and supported by the applicable business policy.

## **23.3 Loan account management**

Future loan accounts should support:

- Loan account numbers.
- Principal balance.
- Interest balances.
- Fees.
- Disbursement records.
- Repayment schedules.
- Payments.
- Outstanding balances.
- Arrears.
- Early settlement.
- Restructuring.
- Account statements.

This must be developed as a proper financial transaction system, not by simply adding an `approved` field to the existing application model.

## **23.4 Repayment management**

Potential payment channels:

- M-Pesa.
- Bank transfers.
- Branch payments.
- Other approved payment providers.

Each payment should have:

- Transaction reference.
- Customer.
- Loan account.
- Amount.
- Payment date.
- Provider.
- Transaction status.
- Reconciliation status.

Use an immutable financial transaction ledger and proper reconciliation processes.

Do not overwrite original transactions when corrections are required. Record reversals and adjustments.

# **24. HOW ALL THE MODULES WORK TOGETHER**

This is one of the most important architectural considerations.

Individual modules should not operate as isolated systems. They should share records and trigger relevant workflows across the platform.

For example, a customer application should automatically create or update a CRM record, generate an application reference, create an administrative task, notify the appropriate staff and initiate the customer acknowledgement process.

## **24.1 End-to-end customer journey**

## **Complete customer journey**

1. **Discover Kitale Capital**

   Customer visits the homepage through search engines, social media, an advertisement or a direct link.
2. **Explore financing products**

   Customer browses the product catalogue and opens a specific product.
3. **Understand financing terms**

   Customer reviews eligibility, requirements, repayment information and product FAQs.
4. **Estimate repayments**

   Customer uses the loan calculator.
5. **Start an application**

   Customer selects Apply Now and the selected product and calculator information are carried forward.
6. **Submit information**

   Customer completes the application form and provides the necessary information.
7. **CRM registration**

   System creates or associates the customer with an existing customer record.
8. **Application registration**

   System generates a unique application reference and saves the application.
9. **Staff notification**

   Relevant application staff receive an internal notification.
10. **Customer acknowledgement**

    Customer receives confirmation through configured communication channels.
11. **Application assignment**

    Application manager assigns the application to an appropriate officer.
12. **Customer follow-up**

    Officer contacts the customer, records communication and requests additional information if needed.
13. **Application review**

    Application is reviewed and routed according to the company's authorised procedures.
14. **Outcome and closure**

    The customer is informed of the outcome or next steps, and the application is closed when its process is complete.

## **24.2 Example of cross-module integration**

Consider a customer applying for a Logbook Loan.

The following operations should happen automatically:

| Module                 | Operation                                    |
| ---------------------- | -------------------------------------------- |
| Public Website         | Customer opens Logbook Loan page             |
| Product Management     | Retrieves published product details          |
| Calculator             | Calculates illustrative repayment            |
| Application            | Captures application information             |
| CRM                    | Creates or matches customer                  |
| Document Management    | Stores submitted private documents           |
| Branch Management      | Records selected branch                      |
| Application Management | Generates reference and creates record       |
| Task Management        | Creates follow-up task if required           |
| Notification           | Sends acknowledgement                        |
| Staff Management       | Determines authorised application handlers   |
| Audit                  | Records important operations                 |
| Reporting              | Includes the application in relevant reports |

The application officer should be able to open one application and access all relevant linked information without manually searching through unrelated modules.

# **25. RECOMMENDED DJANGO PROJECT STRUCTURE**

To support all these modules, use a modular Django monolith.

Do not create one enormous `views.py`, `models.py` or `urls.py`.

Each business area should have its own Django application.

A recommended structure:

```
kitale-capital/
│
├── manage.py
│
├── config/
│   ├── __init__.py
│   ├── urls.py
│   ├── asgi.py
│   ├── wsgi.py
│   │
│   └── settings/
│       ├── __init__.py
│       ├── base.py
│       ├── development.py
│       ├── production.py
│       └── testing.py
│
├── apps/
│   │
│   ├── accounts/
│   │   ├── models/
│   │   ├── views/
│   │   ├── forms/
│   │   ├── services/
│   │   ├── permissions.py
│   │   ├── urls.py
│   │   └── tests/
│   │
│   ├── core/
│   │   ├── models/
│   │   ├── services/
│   │   ├── context_processors.py
│   │   └── utils/
│   │
│   ├── website/
│   │   ├── models/
│   │   ├── views/
│   │   ├── services/
│   │   └── urls.py
│   │
│   ├── cms/
│   │   ├── models/
│   │   ├── views/
│   │   ├── forms/
│   │   ├── services/
│   │   └── urls.py
│   │
│   ├── products/
│   │   ├── models/
│   │   ├── views/
│   │   ├── forms/
│   │   ├── services/
│   │   ├── selectors/
│   │   └── urls.py
│   │
│   ├── calculators/
│   │   ├── models/
│   │   ├── services/
│   │   ├── views/
│   │   ├── calculators/
│   │   └── tests/
│   │
│   ├── customers/
│   │   ├── models/
│   │   ├── views/
│   │   ├── services/
│   │   ├── selectors/
│   │   └── urls.py
│   │
│   ├── applications/
│   │   ├── models/
│   │   ├── views/
│   │   ├── forms/
│   │   ├── services/
│   │   ├── workflows/
│   │   ├── selectors/
│   │   └── urls.py
│   │
│   ├── branches/
│   │   ├── models/
│   │   ├── views/
│   │   ├── services/
│   │   └── urls.py
│   │
│   ├── enquiries/
│   │   ├── models/
│   │   ├── views/
│   │   ├── services/
│   │   └── urls.py
│   │
│   ├── support/
│   │   ├── models/
│   │   ├── views/
│   │   ├── services/
│   │   └── urls.py
│   │
│   ├── tasks/
│   │   ├── models/
│   │   ├── views/
│   │   └── services/
│   │
│   ├── documents/
│   │   ├── models/
│   │   ├── storage.py
│   │   ├── validators.py
│   │   ├── views/
│   │   └── services/
│   │
│   ├── notifications/
│   │   ├── models/
│   │   ├── providers/
│   │   │   ├── email.py
│   │   │   ├── sms.py
│   │   │   └── whatsapp.py
│   │   ├── services/
│   │   ├── templates/
│   │   └── webhooks/
│   │
│   ├── faqs/
│   ├── blog/
│   ├── testimonials/
│   ├── marketing/
│   ├── seo/
│   ├── reports/
│   ├── audit/
│   ├── integrations/
│   └── loan_management/       # Future module
│
├── templates/
│   ├── base/
│   ├── public/
│   ├── dashboard/
│   ├── components/
│   └── partials/
│
├── static/
│   ├── src/
│   │   ├── css/
│   │   └── js/
│   └── dist/
│       ├── css/
│       └── js/
│
├── media/
│   └── public/
│
├── private_storage/
│
├── scripts/
│   ├── deploy_production.sh
│   ├── backup_database.sh
│   └── health_check.sh
│
├── requirements/
│   ├── base.txt
│   ├── development.txt
│   └── production.txt
│
├── tests/
│
├── .env.example
├── .gitignore
├── package.json
└── README.md
```

This is the proposed logical structure. Individual applications can have additional files as their functionality grows.

### **Architectural rules**

1. Models define data structures and database relationships.
2. Forms handle input validation.
3. Views handle HTTP requests and responses.
4. Services handle business operations.
5. Selectors handle complex database retrieval.
6. Workflows handle controlled status transitions.
7. Permissions control access.
8. Templates render the interface.
9. Notifications handle communication.
10. Audit services record important actions.

For example, application submission should be handled by an application service, not by putting all its business logic in a Django view.

# **26. RECOMMENDED URL AND ROUTING STRUCTURE**

The platform should have a clean separation between public, administrative and future customer-facing URLs.

## **26.1 Public website URLs**

| Page                     | URL                                  |
| ------------------------ | ------------------------------------ |
| Homepage                 | `/`                                  |
| About Us                 | `/about/`                            |
| Company Profile          | `/company-profile/`                  |
| Loan Products            | `/loans/`                            |
| Product Categories       | `/loans/category/<slug>/`            |
| Product Details          | `/loans/<slug>/`                     |
| Apply                    | `/apply/`                            |
| Apply for Product        | `/apply/<product-slug>/`             |
| Application Confirmation | `/application/received/<reference>/` |
| Loan Calculator          | `/loan-calculator/`                  |
| Contact                  | `/contact/`                          |
| Branches                 | `/branches/`                         |
| Branch Details           | `/branches/<slug>/`                  |
| Support                  | `/support/`                          |
| Submit Ticket            | `/support/submit/`                   |
| FAQs                     | `/faqs/`                             |
| Blog                     | `/resources/`                        |
| Blog Details             | `/resources/<slug>/`                 |
| Corporate Responsibility | `/corporate-responsibility/`         |
| Privacy Policy           | `/privacy-policy/`                   |
| Terms                    | `/terms-and-conditions/`             |
| Cookie Policy            | `/cookie-policy/`                    |
| Complaints               | `/complaints/`                       |
| Sitemap                  | `/sitemap.xml`                       |
| Robots                   | `/robots.txt`                        |

## **26.2 Administrative URLs**

Use a dedicated dashboard namespace.

```
/dashboard/
│
├── overview/
│
├── customers/
│   ├── all/
│   ├── create/
│   ├── <customer-id>/
│   └── <customer-id>/edit/
│
├── applications/
│   ├── all/
│   ├── new/
│   ├── unassigned/
│   ├── my-applications/
│   ├── <application-id>/
│   └── <application-id>/assign/
│
├── products/
│   ├── all/
│   ├── create/
│   ├── categories/
│   ├── calculator-settings/
│   └── approvals/
│
├── branches/
│   ├── all/
│   ├── create/
│   └── <branch-id>/
│
├── enquiries/
├── support/
├── tasks/
├── cms/
├── faqs/
├── blog/
├── marketing/
├── notifications/
├── reports/
├── staff/
├── permissions/
├── audit/
└── settings/
```

Use UUIDs or internal database identifiers appropriately for detail routes, and always enforce permissions on the server.

## **26.3 HTMX endpoints**

HTMX should power interactions such as:

```
/htmx/products/search/
/htmx/products/filter/
/htmx/calculators/estimate/
/htmx/applications/search/
/htmx/applications/<id>/status/
/htmx/applications/<id>/assign/
/htmx/customers/search/
/htmx/branches/filter/
/htmx/support/<id>/reply/
/htmx/notifications/
/htmx/dashboard/widgets/
```

These endpoints should return HTML fragments where appropriate.

They are not substitutes for business permissions or validation.

# **27. CRITICAL DATABASE RELATIONSHIPS**

The main system entities should be connected as follows.

\#chatgpt-mermaid-\_r_27b\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(237, 237, 237);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_27b\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_27b\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_27b\_ .error-icon{fill:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_27b\_ .error-text{fill:rgb(237, 237, 237);stroke:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_27b\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_27b\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_27b\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_27b\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_27b\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_27b\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_27b\_ .marker{fill:rgb(175, 175, 175);stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_27b\_ .marker.cross{stroke:rgb(175, 175, 175);}#chatgpt-mermaid-\_r_27b\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_27b\_ p{margin:0;}#chatgpt-mermaid-\_r_27b\_ .entityBox{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_27b\_ .relationshipLabelBox{fill:rgb(48, 48, 48);opacity:0.7;background-color:rgb(48, 48, 48);}#chatgpt-mermaid-\_r_27b\_ .relationshipLabelBox rect{opacity:0.5;}#chatgpt-mermaid-\_r_27b\_ .labelBkg{background-color:rgba(48, 48, 48, 0.5);}#chatgpt-mermaid-\_r_27b\_ .edgeLabel{background-color:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_27b\_ .edgeLabel .label rect{fill:rgb(0, 0, 0);}#chatgpt-mermaid-\_r_27b\_ .edgeLabel .label text{fill:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_27b\_ .edgeLabel .label{fill:rgb(31, 78, 148);font-size:14px;}#chatgpt-mermaid-\_r_27b\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(237, 237, 237);}#chatgpt-mermaid-\_r_27b\_ .edge-pattern-dashed{stroke-dasharray:8,8;}#chatgpt-mermaid-\_r_27b\_ .node rect,#chatgpt-mermaid-\_r_27b\_ .node circle,#chatgpt-mermaid-\_r_27b\_ .node ellipse,#chatgpt-mermaid-\_r_27b\_ .node polygon{fill:rgb(9, 23, 44);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-\_r_27b\_ .relationshipLine{stroke:rgb(175, 175, 175);stroke-width:1px;fill:none;}#chatgpt-mermaid-\_r_27b\_ .marker{fill:none!important;stroke:rgb(175, 175, 175)!important;stroke-width:1;}#chatgpt-mermaid-\_r_27b\_ [data-look=neo].labelBkg{background-color:rgba(48, 48, 48, 0.5);}#chatgpt-mermaid-\_r_27b\_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-\_r_27b\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_27b\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_27b\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_27b\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_27b\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_27b\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_27b\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_27b\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_27b\_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-\_r_27b\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_27b\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_27b\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_27b\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_27b\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_27b\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_27b\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_27b\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}CUSTOMERLOAN_APPLICATIONCONTACT_ENQUIRYSUPPORT_TICKETDOCUMENTCUSTOMER_NOTECONSENTPRODUCT_CATEGORYPRODUCTPRODUCT_FEEPRODUCT_REQUIREMENTCALCULATIONAPPLICATION_ACTIVITYAPPLICATION_DOCUMENTFOLLOW_UPBRANCHSTAFFSTAFF_BRANCHSUPPORT_MESSAGETICKET_ACTIVITYTASKAUDIT_LOGNOTIFICATIONNOTIFICATION_LOGPAGEPAGE_SECTIONARTICLE_CATEGORYARTICLEsubmitscreatesraisesownshasprovidescontainsdefinesreceivesrequiresconfiguresrecordscontainsgeneratespreferred_atassigned_tohasassigned_tocontainsrecordsassignedperformsgeneratesreceivescontainscontains

A few implementation considerations:

- A customer may have multiple applications.
- A product may receive multiple applications.
- An application may have multiple documents.
- An application may have multiple follow-ups.
- A staff member may handle multiple applications.
- A branch may have multiple staff members.
- A ticket may contain multiple customer/staff messages.
- Every important business record should retain its history.
- Customer consent records should be independently traceable.

For production, use explicit database constraints and indexes, not just application-level validation.

# **28. IMPORTANT AUTOMATION RULES**

The system should automate repetitive administrative work while preserving human control over important business decisions.

| Trigger                         | Automated action                          |
| ------------------------------- | ----------------------------------------- |
| New application submitted       | Generate reference and notify staff       |
| New customer created            | Generate customer number                  |
| Application assigned            | Notify assigned officer                   |
| Follow-up becomes due           | Show dashboard reminder                   |
| Follow-up overdue               | Flag record for attention                 |
| New ticket submitted            | Generate ticket reference                 |
| Ticket assigned                 | Notify support officer                    |
| Customer sends a response       | Update ticket activity                    |
| Product approved                | Make it eligible for publication          |
| Product expires or is suspended | Remove from new application availability  |
| Banner end date reached         | Stop displaying banner                    |
| Article published               | Include in eligible sitemap               |
| Staff account deactivated       | Block future login                        |
| Notification fails              | Record failure and allow controlled retry |
| Document rejected               | Create replacement-document action        |

Do not automatically make credit decisions or change financial terms without the appropriate authorised workflow.

# **29. NON-FUNCTIONAL REQUIREMENTS**

These are system qualities that apply across every module.

| Area            | Requirement                                   |
| --------------- | --------------------------------------------- |
| Reliability     | Graceful error handling                       |
| Security        | Role-based and record-level access            |
| Performance     | Efficient database queries                    |
| Scalability     | Modular application architecture              |
| Accessibility   | WCAG 2.2 AA target                            |
| Responsiveness  | Desktop, tablet and mobile                    |
| Maintainability | Reusable Django services and components       |
| Data integrity  | MySQL constraints and transactions            |
| Auditability    | Traceable sensitive operations                |
| SEO             | Search-friendly public pages                  |
| Privacy         | Purpose limitation and data minimisation      |
| Deployment      | Compatible with verified cPanel capabilities  |
| Backup          | Database and private file recovery            |
| Monitoring      | Application error and availability monitoring |

## **29.1 Recommended technical implementation decisions**

| Technology            | Responsibility                     |
| --------------------- | ---------------------------------- |
| Django                | Backend and business logic         |
| MySQL                 | Primary database                   |
| Tailwind CSS          | Styling                            |
| DaisyUI               | Reusable UI components             |
| HTMX                  | Server-driven dynamic interactions |
| Alpine.js             | Lightweight frontend interactions  |
| Django Templates      | HTML rendering                     |
| Pillow                | Image processing                   |
| Django Email          | Email integration                  |
| SMTP                  | Email delivery                     |
| SMS provider          | SMS delivery                       |
| WhatsApp Business API | Messaging integration              |
| Passenger             | cPanel application execution       |
| Git                   | Version control                    |

**DaisyUI recommendation:** Use DaisyUI as the primary component library rather than mixing multiple component libraries throughout the project. This will provide a more consistent design system and reduce unnecessary CSS complexity. You can still write custom Tailwind components for Kitale Capital's premium corporate identity.

# **30. FINAL DEVELOPMENT PRIORITIES**

Although the full specification describes more than twenty modules, they should not all be developed simultaneously.

I recommend dividing the implementation into three major releases.

**Release 1 – Corporate Website and Lead Management**

First priority

The first complete, deployable version.

- Foundation and authentication.
- Corporate website.
- CMS.
- Loan product management.
- Loan calculator.
- Application management.
- CRM.
- Branch directory.
- Contact enquiries.
- Customer support.
- Staff management.
- Notifications.
- Reporting.
- Security and deployment.

**Release 2 – Advanced Business Operations**

Improve internal operational efficiency.

- Advanced task management.
- Advanced complaints management.
- Marketing campaigns.
- Customer communication management.
- Advanced analytics.
- Customer portal.
- Application document verification.
- Advanced branch operations.
- WhatsApp integration.

**Release 3 – Digital Lending Platform**

A separately authorised and developed lending system.

- KYC.
- Credit assessment.
- Underwriting.
- Approval workflows.
- Loan agreements.
- Disbursement.
- Loan accounts.
- Repayment management.
- Collections.
- M-Pesa integration.
- Financial reconciliation.

## **31. What should be considered complete in Release 1?**

The first release should be considered complete when the following scenario works from beginning to end:

**Scenario: A prospective customer applies for financing through the Kitale Capital website.**

1. Customer visits the website.
2. Customer explores available financing products.
3. Customer opens a product detail page.
4. Customer checks eligibility and requirements.
5. Customer uses the loan calculator.
6. Customer clicks Apply Now.
7. Product information is carried into the application form.
8. Customer completes and submits the form.
9. Django validates the submission.
10. Customer record is created or matched.
11. Application reference is generated.
12. Application is stored in MySQL.
13. Application appears in the administration dashboard.
14. Appropriate staff receive a notification.
15. Application manager assigns the application.
16. Assigned officer sees the application in their workspace.
17. Officer contacts the customer.
18. Officer records the interaction.
19. Officer requests additional information if necessary.
20. Customer receives an appropriate notification.
21. Customer's information and application history remain accessible to authorised staff.
22. Application status is updated.
23. Management can view the application in reports.
24. Every important action is recorded in the audit log.

If this workflow works reliably, the foundation of Kitale Capital's digital business operations is established.

# **32. My final architectural recommendation**

There is one important distinction I would maintain throughout the entire development process:

**Kitale Capital should initially be developed as a corporate financial-services website with a comprehensive CRM, application management and customer service backend. It should not prematurely become a full loan management or core banking system.**

This keeps the first deployment achievable on cPanel while ensuring the architecture is sufficiently robust for future expansion.

The public website, CMS, product catalogue, calculator, CRM, applications, branches and support modules should all be fully functional in Release 1.

The future lending platform should build upon the same customer and product foundation, with its own dedicated financial transaction, underwriting and accounting architecture.

**The next logical development activity is to convert this functional blueprint into a detailed Django implementation specification**, defining every model and field, database relationship, application route, view, service, permission, dashboard screen, HTMX interaction and acceptance test. That would serve as the actual engineering blueprint to follow during local development and subsequent cPanel deployment.
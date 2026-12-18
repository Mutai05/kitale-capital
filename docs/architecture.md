# Kitale Capital — Architecture

## Overview

A modular Django monolith with three user-facing environments sharing one backend and one MySQL database.

```
Public Website  ←→  CMS Dashboard  ←→  Administration Dashboard
                         ↕
                 Shared Django Backend
                         ↕
              MySQL + Private Storage
```

## Three environments

| Environment | URL prefix | Users |
|---|---|---|
| Public website | `/` | Visitors, customers |
| CMS Dashboard | `/cms/` | Content editors, publishers |
| Administration | `/administration/` | Staff, officers, managers |

## Django apps

| App | Responsibility |
|---|---|
| `accounts` | Custom user model, authentication, password reset, staff management |
| `core` | Site settings, navigation menus, homepage sections, rate limiting |
| `products` | Loan product catalogue, publishing workflow |
| `calculators` | Backend calculation engine, estimate snapshots |
| `applications` | Multi-step application wizard, CRM matching, workflow |
| `customers` | Customer registry, notes, consent |
| `crm` | CRM interactions (future expansion) |
| `branches` | Branch directory and management |
| `contact` | General contact enquiries |
| `support` | Support tickets, conversations |
| `faqs` | FAQ management |
| `blog` | Articles and financial education |
| `testimonials` | Reserved (model in `marketing`) |
| `marketing` | Banners, newsletter, testimonials |
| `notifications` | Email dispatch, templates, logs |
| `pages` | CMS-managed static pages |
| `reports` | Analytics, exports, audit log viewer |
| `audit` | AuditLog model and service |
| `cms_app` | CMS dashboard views |
| `seo` | robots.txt, sitemap |

## Key architectural decisions

- Custom `User` model created before first migration
- Financial product status transitions enforced by `products/workflow.py`
- Application status transitions enforced by `applications/workflow.py`
- Role-based permissions checked server-side in `accounts/permissions.py`
- Customer documents stored in `private_storage/` via `PrivateDocumentStorage`
- Calculator estimates snapshotted in `CalculationRecord` before the apply handoff
- Consent stored as `CustomerConsent` records with IP address
- Navigation menus are database-driven via `NavigationMenu`/`NavigationItem`
- Homepage sections are database-driven via `HomepageSection`
- Rate limiting uses Django's cache framework (no extra dependencies)

## URL namespaces

```
cms:            /cms/
administration: /administration/
core:           /
products:       /loans/
calculators:    /loan-calculator/
applications:   /apply/
branches:       /branches/
contact:        /contact/
support:        /support/
faqs:           /faqs/
blog:           /resources/
pages:          (catch-all)
reports_*:      /administration/reports/  (flat names, no namespace)
```

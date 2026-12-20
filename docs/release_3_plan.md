# Release 3 Proposal — Lending Operations

## Status and approval gate

This is a proposal for review, not an authorization to implement or operate lending decisions. Release 3 includes regulated, financially consequential workflows. No eligibility rules, credit decisions, pricing, disbursements, repayment postings, collections actions, or live provider integrations should be implemented until the required business, legal/compliance, operational, and provider inputs below are approved in writing.

## Outcomes

- Give authorized staff a controlled and auditable underwriting decision workflow.
- Make approved lending terms explicit and immutable for each loan offer.
- Support safe disbursement and repayment reconciliation without duplicate financial postings.
- Provide operational visibility for arrears and collections while preventing unapproved customer-impacting actions.
- Integrate payment channels through documented provider contracts, sandbox tests, and operational controls.

## Required inputs before implementation

### Business and credit policy

- Eligible customer and product criteria, required documents, affordability methodology, and decision authority matrix.
- Permitted underwriting outcomes, decision reasons, referral rules, exception handling, and reconsideration/appeal procedures.
- Approved rates, fees, repayment frequencies, term limits, rounding, grace periods, penalty rules, and any restructuring policy.
- Disbursement prerequisites, maker/checker requirements, cancellation handling, and treatment of failed or returned disbursements.
- Repayment allocation waterfall, partial/overpayment behavior, reversals, refunds, and reconciliation ownership.
- Delinquency stages, contact cadence, escalation, hardship handling, and prohibited collection conduct.

### Legal, compliance, and privacy

- Legal/compliance review of product terms, customer notices, decision disclosures, record retention, complaints/appeals, and collection communications.
- Approved KYC/AML and sanctions-screening responsibilities, evidence requirements, and escalation paths.
- Data minimization, access controls, retention/deletion, data-subject request handling, and breach-response requirements.
- A documented review of applicable Kenyan regulatory and consumer-protection obligations by qualified internal or external counsel. The engineering team must not infer policy from code or public marketing copy.
- Approval of auditability requirements, decision explainability, model governance (if scoring models are used), and periodic control testing.

### Provider and operations readiness

- Signed provider specifications and commercial/operational contracts for payments, disbursements, identity/KYC, or credit bureau services as applicable.
- Sandbox credentials and test accounts supplied through approved secret-management channels; callback signatures, retry semantics, idempotency, rate limits, and error catalogs documented.
- Settlement, reconciliation, dispute, refund, reversal, and outage runbooks with named business owners.
- Production credential custody, rotation, monitoring, alerting, support contacts, service levels, and incident escalation.
- Finance-approved reconciliation reports and accounting/ledger integration requirements.

## Proposed implementation phases

### Phase 0 — Policy and control discovery

- Conduct structured workshops with Credit, Operations, Finance, Customer Support, Legal/Compliance, Security, and provider owners.
- Capture approved decision tables, role matrix, financial examples, exception cases, customer communications, and retention rules.
- Produce a signed requirements baseline and a traceability matrix mapping every rule to a test and an accountable owner.
- **Exit gate:** policy and compliance sign-off; no implementation of financial decision rules before this gate.

### Phase 1 — Domain and security design

- Define loan account, offer/terms snapshot, decision, disbursement instruction, payment transaction, allocation, reversal, reconciliation, and collections-event models.
- Specify state machines, immutable financial event rules, idempotency keys, concurrency behavior, and double-entry/accounting boundaries.
- Threat-model staff permissions, customer data, provider callbacks, fraud/abuse cases, and secrets handling.
- Define audit-event schema and least-privilege maker/checker permissions.
- **Exit gate:** architecture, data model, threat model, and access matrix reviewed by system owners.

### Phase 2 — Underwriting and decision workflow

- Implement the approved application review checklist and document-verification states.
- Encode only approved eligibility and affordability rules with versioned policy references and reproducible decision inputs.
- Record decisions, reasons, reviewer identity, timestamps, policy version, and any required second approval.
- Ensure rejected, referred, expired, and withdrawn cases have explicit transitions and customer-facing communication.
- Add adversarial boundary tests and business-approved golden cases; do not use synthetic assumptions as policy.
- **Exit gate:** policy owner validates a representative decision set and authorized staff complete UAT.

### Phase 3 — Offer acceptance and disbursement

- Generate a customer-readable offer from the approved terms snapshot and capture required acceptance evidence.
- Add maker/checker review, disbursement instruction states, provider adapter, idempotent submission, callback verification, and failure recovery.
- Prevent duplicate disbursement through transaction-level idempotency and reconciliation controls.
- Add operational review queues and auditable manual recovery paths.
- **Exit gate:** provider sandbox certification, finance reconciliation sign-off, security testing, and controlled pilot approval.

### Phase 4 — Repayments and reconciliation

- Integrate approved payment channels behind provider-specific adapters.
- Verify callbacks, deduplicate provider events, store immutable transactions, and allocate receipts using the approved waterfall.
- Support reversals and refunds as compensating events; do not edit posted financial history in place.
- Provide daily settlement and exception reconciliation with visible unallocated/duplicate/missing transactions.
- **Exit gate:** provider certification, accounting validation, end-to-end reconciliation UAT, and documented operational ownership.

### Phase 5 — Arrears and collections operations

- Calculate arrears from reconciled ledger facts and the approved schedule, including approved grace and restructuring behavior.
- Provide staff work queues, customer communication history, escalation, dispute/hardship flags, and role-based access.
- Enforce approved contact policies, channel preferences, quiet periods, opt-outs, and prohibited-action safeguards.
- Keep any automated customer-impacting action disabled until separately approved and tested.
- **Exit gate:** compliance sign-off on communication templates and collections workflow; staff training and incident runbooks ready.

### Phase 6 — Assurance, rollout, and operations

- Run migration rehearsal, backup/restore test, access review, load tests, dependency/provider outage exercises, and security assessment.
- Reconcile test and pilot ledgers independently; establish monitoring for transaction failures, callback delays, duplicates, and reconciliation gaps.
- Roll out behind role/feature controls, begin with a small approved pilot, and maintain a rollback/containment plan.
- Review outcomes and exceptions with business owners before expanding availability.

## Cross-cutting acceptance criteria

- Every financial state change is attributable, timestamped, auditable, and linked to approved policy and source evidence.
- Replayed requests or provider callbacks cannot create duplicate decisions, disbursements, payments, or allocations.
- Money uses fixed-precision decimal arithmetic; ledger entries are immutable and corrections use compensating entries.
- Unauthorized roles cannot approve their own work or perform prohibited transitions.
- Failure, timeout, retry, reversal, and reconciliation paths have tests and operational runbooks.
- Customer notices reflect approved terms and are emitted only after the relevant persisted state transition succeeds.
- Production secrets are never stored in source control, fixtures, logs, or client-visible configuration.

## Decisions requested

Before starting Release 3, approve or provide:

1. The business and credit policy owners and the policy documentation/version to implement.
2. Legal/compliance sign-off and required customer disclosures/retention rules.
3. Initial provider(s), their signed API specifications, sandbox access, and operational contacts.
4. Finance-approved ledger and reconciliation requirements.
5. Pilot scope, responsible operational owners, and explicit go-live authorization gates.

Until these inputs are supplied and approved, Release 3 remains planning-only.

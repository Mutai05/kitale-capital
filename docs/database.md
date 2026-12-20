# Kitale Capital — Database Notes

## Engine
MySQL 8.0+ · InnoDB · utf8mb4

## Key design rules
- `DecimalField` for all monetary values — never float
- Soft delete / archive for applications, customers, and documents (legal retention)
- `SELECT FOR UPDATE` in `generate_reference()` to prevent duplicate sequences
- Timezone-aware `DateTimeField` throughout (Africa/Nairobi)

## Reference number formats
| Entity | Format | Example |
|---|---|---|
| Application | KC-APP-YYYY-000001 | KC-APP-2026-000001 |
| Customer | KC-CUS-000001 | KC-CUS-000001 |
| Support ticket | KC-TKT-YYYY-000001 | KC-TKT-2026-000001 |
| Contact enquiry | KC-ENQ-YYYY-000001 | KC-ENQ-2026-000001 |
| Staff task | KC-TASK-YYYY-000001 | KC-TASK-2026-000001 |
| Calculator estimate | KC-CAL-xxxxxxxx | KC-CAL-A4F8B5FA2B |

## Principal table relationships
```
Customer ←→ LoanApplication ←→ ApplicationDocument (private storage)
         ←→ SupportTicket   ←→ SupportMessage
         ←→ StaffTask (optional customer/application/enquiry/ticket links)
         ←→ CustomerConsent
         ←→ CustomerNote

Product ←→ ProductCategory
        ←→ ProductFee
        ←→ ProductRequirement
        ←→ CalculationRecord
        ←→ LoanApplication

Branch ←→ LoanApplication (preferred / assigned)
       ←→ User (staff)
       ←→ StaffTask

SupportTicket → FormalComplaint → ComplaintEscalation
              → SupportSLA (category/priority target)

Campaign → User (creator, reviewer, publisher)
NewsletterSubscriber → unique unsubscribe token and suppression timestamp

AuditLog → GenericForeignKey → any model
NotificationLog → NotificationTemplate
```

## Private storage
Customer documents live under `PRIVATE_STORAGE_ROOT` (outside publicly served paths).
Never accessible via a guessable URL — only through authenticated download views.

## Migrations
Run with `python manage.py migrate --noinput` after every deployment.
Always run `backup_database.sh` before applying migrations in production.

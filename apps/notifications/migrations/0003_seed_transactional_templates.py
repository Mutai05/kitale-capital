from django.db import migrations


TEMPLATES = [
    (
        "application_acknowledgement",
        "We received your financing enquiry — {{ reference }}",
        "Hello {{ first_name }},\n\n"
        "We have received your enquiry for {{ product }}. Your reference is {{ reference }}. "
        "Our team will contact you using the details you provided.\n\n"
        "Submitting an enquiry does not constitute an approved loan. All applications are "
        "subject to assessment and verification.\n\n{{ site_name }}",
    ),
    (
        "internal_new_application",
        "New financing enquiry {{ reference }}",
        "A new financing enquiry was submitted.\n\n"
        "Applicant: {{ name }}\nPhone: {{ phone }}\nProduct: {{ product }}\n"
        "Requested amount: KES {{ amount }}\nReference: {{ reference }}",
    ),
    (
        "application_status_update",
        "Update on your Kitale Capital application {{ reference }}",
        "Hello {{ first_name }},\n\n"
        "The status of your financing enquiry {{ reference }} has changed from "
        "{{ previous_status }} to {{ status }}.\n"
        "{% if status == 'Documents Requested' %}"
        "Please sign in or register at {{ portal_url }} to securely upload the requested documents.\n"
        "{% endif %}"
        "Our team will contact you if further information is needed.\n\n"
        "This update is about your enquiry and is not a loan disbursement.\nKitale Capital",
    ),
    (
        "application_assigned_officer",
        "Application {{ reference }} assigned to you",
        "A financing enquiry has been assigned to you.\n\n"
        "Reference: {{ reference }}\nApplicant: {{ name }}\nPhone: {{ phone }}\n"
        "Product: {{ product }}\nOpen the record: {{ application_url }}",
    ),
    (
        "contact_acknowledgement",
        "We received your enquiry — {{ reference }}",
        "Hello {{ name }},\n\n"
        "Thank you for contacting Kitale Capital. We have received your enquiry and will "
        "follow up using the contact details you provided.\nReference: {{ reference }}",
    ),
    (
        "internal_new_enquiry",
        "New contact enquiry {{ reference }}",
        "A new contact enquiry was submitted.\n\n"
        "Reference: {{ reference }}\nName: {{ name }}\nSubject: {{ subject }}",
    ),
    (
        "ticket_acknowledgement",
        "Support request received — {{ reference }}",
        "Hello {{ name }},\n\n"
        "We have received your support request: {{ subject }}.\n"
        "Reference: {{ reference }}\nOur support team will respond using your preferred contact details.",
    ),
    (
        "internal_new_ticket",
        "New support request {{ reference }}",
        "A new support request was submitted.\n\n"
        "Reference: {{ reference }}\nName: {{ name }}\nSubject: {{ subject }}",
    ),
    (
        "ticket_reply",
        "A reply is available for support request {{ reference }}",
        "Hello {{ name }},\n\n"
        "Our team has replied to support request {{ reference }}.\n\n"
        "{{ message }}\n\nKitale Capital Support",
    ),
    (
        "ticket_assigned_officer",
        "Support request {{ reference }} assigned to you",
        "A support request has been assigned to you.\n\n"
        "Reference: {{ reference }}\nSubject: {{ subject }}\n"
        "Open the administration dashboard to respond.",
    ),
    (
        "newsletter_broadcast",
        "{{ subject }}",
        "Hello {{ name }},\n\n{{ body }}\n\n"
        "You are receiving this message because you subscribed to Kitale Capital updates.\n"
        "To unsubscribe, visit {{ unsubscribe_url }}",
    ),
    (
        "task_assigned",
        "Task assigned to you: {{ reference }}",
        "A task has been assigned to you.\n\n"
        "{{ title }}\nReference: {{ reference }}\nDue: {{ due_at }}\n"
        "Open task: {{ task_url }}",
    ),
    (
        "complaint_assigned",
        "Complaint assigned to you: {{ reference }}",
        "A formal complaint has been assigned to you.\n\n"
        "Reference: {{ reference }}\nSubject: {{ subject }}\n"
        "Open complaint: {{ complaint_url }}",
    ),
    (
        "complaint_resolution",
        "Resolution for your complaint {{ reference }}",
        "Hello {{ name }},\n\n"
        "We have recorded the following resolution for your formal complaint "
        "{{ reference }}:\n\n{{ resolution }}\n\nKitale Capital",
    ),
]


def seed_templates(apps, schema_editor):
    template_model = apps.get_model("notifications", "NotificationTemplate")
    for code, subject, body in TEMPLATES:
        template_model.objects.get_or_create(
            code=code,
            defaults={
                "channel": "email",
                "subject": subject,
                "body": body,
                "is_active": True,
            },
        )


class Migration(migrations.Migration):
    dependencies = [
        ("notifications", "0002_notificationlog_delivery_metadata"),
    ]

    operations = [
        migrations.RunPython(seed_templates, migrations.RunPython.noop),
    ]

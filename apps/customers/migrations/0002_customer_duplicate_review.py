from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("customers", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="customer",
            name="duplicate_review_notes",
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name="customer",
            name="duplicate_reviewed_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="customer",
            name="duplicate_reviewed_by",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="reviewed_duplicate_customers",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AddField(
            model_name="customer",
            name="duplicate_status",
            field=models.CharField(
                choices=[
                    ("not_reviewed", "Not Reviewed"),
                    ("confirmed_unique", "Confirmed Unique"),
                    ("confirmed_duplicate", "Confirmed Duplicate"),
                    ("merged", "Merged"),
                ],
                db_index=True,
                default="not_reviewed",
                max_length=30,
            ),
        ),
    ]

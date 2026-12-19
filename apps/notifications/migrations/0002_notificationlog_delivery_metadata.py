from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("notifications", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="notificationlog",
            name="attempt_count",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="notificationlog",
            name="provider_reference",
            field=models.CharField(blank=True, max_length=300),
        ),
        migrations.AddField(
            model_name="notificationlog",
            name="updated_at",
            field=models.DateTimeField(auto_now=True),
        ),
        migrations.AddField(
            model_name="notificationlog",
            name="next_attempt_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]

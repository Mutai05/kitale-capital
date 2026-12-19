import os
import time
from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    help = "Remove abandoned wizard document uploads older than 24 hours."

    def add_arguments(self, parser):
        parser.add_argument("--hours", type=int, default=24)

    def handle(self, *args, **options):
        wizard_dir = os.path.join(settings.PRIVATE_STORAGE_ROOT, "wizard")
        cutoff = time.time() - (options["hours"] * 3600)
        removed = 0

        if not os.path.isdir(wizard_dir):
            self.stdout.write(self.style.SUCCESS("Removed 0 temporary documents"))
            return

        for name in os.listdir(wizard_dir):
            path = os.path.join(wizard_dir, name)
            if os.path.isfile(path) and os.path.getmtime(path) < cutoff:
                os.unlink(path)
                removed += 1

        self.stdout.write(self.style.SUCCESS(f"Removed {removed} temporary documents"))

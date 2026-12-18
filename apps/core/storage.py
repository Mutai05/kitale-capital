"""
core/storage.py — private document storage.

Customer and application documents are never served from public media URLs.
They live under PRIVATE_STORAGE_ROOT and are only readable through
authenticated download views.
"""

from django.conf import settings
from django.core.files.storage import FileSystemStorage


class PrivateDocumentStorage(FileSystemStorage):
    def __init__(self, *args, **kwargs):
        super().__init__(
            location=settings.PRIVATE_STORAGE_ROOT,
            base_url="/administration/documents/",  # never a real static URL
            *args,
            **kwargs,
        )

    def url(self, name):
        # Storage URLs are intentionally unusable; downloads go through views.
        raise NotImplementedError("Private documents must be downloaded via authenticated views.")

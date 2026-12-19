"""seo/signals.py — Invalidate the redirect cache when rules change."""

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import Redirect
from .middleware import RedirectMiddleware


@receiver(post_save, sender=Redirect)
@receiver(post_delete, sender=Redirect)
def invalidate_redirect_cache(sender, **kwargs):
    RedirectMiddleware.invalidate_cache()

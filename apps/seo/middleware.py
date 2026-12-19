"""
seo/middleware.py — Redirect middleware.

Checks every incoming request against active Redirect rules.
Increments the hit counter on each match and returns the
appropriate 301 or 302 response.

Order matters: add this BEFORE WhiteNoise but AFTER SecurityMiddleware.
"""

from django.http import HttpResponsePermanentRedirect, HttpResponseRedirect
from django.utils.deprecation import MiddlewareMixin


_REDIRECT_CACHE_VERSION = 0
_CACHE_KEY = "kc:seo:redirects:v{}"


def _load_redirects():
    """Load all active redirects keyed by from_path."""
    from .models import Redirect
    return {
        r.from_path: r
        for r in Redirect.objects.filter(is_active=True)
    }


class RedirectMiddleware(MiddlewareMixin):
    """
    Process every request and apply any matching active redirect rule.
    Uses an in-process dict cache refreshed on first request after startup.
    For production on multiple workers use a shared cache (Redis/Memcached)
    or rely on the database query directly (acceptable at low traffic).
    """

    _rules = None

    def process_request(self, request):
        if self.__class__._rules is None:
            try:
                self.__class__._rules = _load_redirects()
            except Exception:
                # DB may not be ready on first run / test
                self.__class__._rules = {}

        path = request.path_info
        redirect = self.__class__._rules.get(path)

        if redirect is None:
            return None  # no match — continue normally

        # Increment hit counter asynchronously (best-effort, non-blocking)
        try:
            from .models import Redirect as _R
            _R.objects.filter(pk=redirect.pk).update(hits=redirect.hits + 1)
        except Exception:
            pass

        dest = redirect.to_path
        if redirect.redirect_type == "301":
            return HttpResponsePermanentRedirect(dest)
        return HttpResponseRedirect(dest)

    @classmethod
    def invalidate_cache(cls):
        """Call this after any Redirect is saved/deleted to force a refresh."""
        cls._rules = None

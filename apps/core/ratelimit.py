"""
core/ratelimit.py — lightweight IP-based rate limiting using Django's cache.

No external dependencies. Uses the default cache backend (LocMemCache in
development, intended to be a persistent cache in production).
"""

from django.core.cache import cache
from django.http import HttpResponse
from django.conf import settings


def _ip(request) -> str:
    remote_addr = request.META.get("REMOTE_ADDR", "0.0.0.0")
    trusted = getattr(settings, "TRUSTED_PROXY_IPS", set())
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded and remote_addr in trusted:
        return forwarded.split(",")[0].strip()
    return remote_addr


def rate_limit(request, key_prefix: str, limit: int = 10, window: int = 60) -> bool:
    """
    Return True if the request should be REJECTED (over the limit).

    key_prefix  — logical name for the endpoint (e.g. "calc", "apply", "contact")
    limit       — maximum requests per IP per window
    window      — window size in seconds
    """
    key = f"rl:{key_prefix}:{_ip(request)}"
    added = cache.add(key, 1, timeout=window)
    if added:
        return False
    try:
        count = cache.incr(key)
    except ValueError:
        cache.set(key, 1, timeout=window)
        count = 1
    if count > limit:
        return True
    return False


def rate_limit_response(endpoint_name: str = "this endpoint") -> HttpResponse:
    return HttpResponse(
        f"<p>You have made too many requests to {endpoint_name}. "
        "Please wait a moment before trying again.</p>",
        status=429,
        content_type="text/html",
    )

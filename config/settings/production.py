"""
Kitale Capital — Production Settings (cPanel / Phusion Passenger)
"""

import os

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F401, F403

DEBUG = False

if (
    len(SECRET_KEY.strip()) < 50  # noqa: F405
    or SECRET_KEY.strip() in {"unsafe-default-key-change-me", "your-secret-key-here"}  # noqa: F405
):
    raise ImproperlyConfigured(
        "Set DJANGO_SECRET_KEY to a unique, random value of at least 50 characters."
    )

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        "DJANGO_ALLOWED_HOSTS", "kitalecapital.softwaretechub.com"
    ).split(",")
    if host.strip()
]
if not ALLOWED_HOSTS:
    raise ImproperlyConfigured("Set DJANGO_ALLOWED_HOSTS to the production hostnames.")
SITE_URL = (
    os.environ.get("SITE_URL") or "https://kitalecapital.softwaretechub.com"
).rstrip("/")

# ─── Database (MySQL in production) ──────────────────────────────────────────

_required_database_settings = ("DB_NAME", "DB_USER", "DB_PASSWORD")
_missing_database_settings = [
    name for name in _required_database_settings if not os.environ.get(name)
]
if _missing_database_settings:
    raise ImproperlyConfigured(
        "Set the production database variables: "
        + ", ".join(_missing_database_settings)
    )

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": os.environ.get("DB_NAME"),
        "USER": os.environ.get("DB_USER"),
        "PASSWORD": os.environ.get("DB_PASSWORD"),
        "HOST": os.environ.get("DB_HOST", "localhost"),
        "PORT": os.environ.get("DB_PORT", "3306"),
        "OPTIONS": {
            "charset": "utf8mb4",
            "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

# ─── Email ────────────────────────────────────────────────────────────────────

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = os.environ.get("EMAIL_HOST")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", 587))
EMAIL_USE_SSL = os.environ.get("EMAIL_USE_SSL", "False").strip().lower() in {
    "1",
    "true",
    "yes",
    "on",
}
EMAIL_USE_TLS = os.environ.get(
    "EMAIL_USE_TLS", "False" if EMAIL_USE_SSL else "True"
).strip().lower() in {"1", "true", "yes", "on"}
if EMAIL_USE_SSL and EMAIL_USE_TLS:
    raise ImproperlyConfigured("Set only one of EMAIL_USE_SSL or EMAIL_USE_TLS.")
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD")

# ─── Security ────────────────────────────────────────────────────────────────

SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True

# ─── Static files ─────────────────────────────────────────────────────────────

STATIC_ROOT = BASE_DIR / "staticfiles"  # noqa: F405
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

# ─── Logging ─────────────────────────────────────────────────────────────────

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {"format": "{levelname} {asctime} {module} {message}", "style": "{"},
    },
    "handlers": {
        "file": {
            "level": "ERROR",
            "class": "logging.FileHandler",
            "filename": BASE_DIR / "logs" / "error.log",  # noqa: F405
            "formatter": "verbose",
        },
    },
    "root": {
        "handlers": ["file"],
        "level": "ERROR",
    },
}

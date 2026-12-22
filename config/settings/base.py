"""
Kitale Capital — Base Settings
Shared across all environments. Do not add environment-specific values here.
"""

import os
from pathlib import Path

import pymysql
from dotenv import load_dotenv

# ─── Paths ───────────────────────────────────────────────────────────────────

BASE_DIR = Path(__file__).resolve().parent.parent.parent

if os.environ.get("DJANGO_SETTINGS_MODULE") == "config.settings.production":
    load_dotenv(BASE_DIR / ".env.production")

load_dotenv(BASE_DIR / ".env")

pymysql.install_as_MySQLdb()

# ─── Cache ───────────────────────────────────────────────────────────────────

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "kitale-capital-cache",
    }
}

TRUSTED_PROXY_IPS = {
    ip.strip()
    for ip in os.environ.get("TRUSTED_PROXY_IPS", "").split(",")
    if ip.strip()
}

# ─── Security ────────────────────────────────────────────────────────────────

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "unsafe-default-key-change-me")

# ─── Applications ────────────────────────────────────────────────────────────

DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "django.contrib.sitemaps",
]

THIRD_PARTY_APPS = [
    "widget_tweaks",
]

LOCAL_APPS = [
    "apps.accounts",
    "apps.core",
    "apps.pages",
    "apps.products",
    "apps.calculators",
    "apps.applications",
    "apps.customers",
    "apps.crm",
    "apps.branches",
    "apps.contact",
    "apps.support",
    "apps.faqs",
    "apps.blog",
    "apps.testimonials",
    "apps.marketing",
    "apps.notifications",
    "apps.reports",
    "apps.audit",
    "apps.cms_app",
    "apps.seo",
    "apps.portal",
    "apps.tasks",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS
TEST_RUNNER = "config.test_runner.KitaleTestRunner"

# ─── Middleware ───────────────────────────────────────────────────────────────

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "apps.seo.middleware.RedirectMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# ─── URLs ─────────────────────────────────────────────────────────────────────

ROOT_URLCONF = "config.urls"

# ─── Templates ───────────────────────────────────────────────────────────────

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context_processors.site_settings",
                "apps.core.context_processors.navigation",
                "apps.cms_app.context_processors.cms_navigation",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# ─── Authentication ───────────────────────────────────────────────────────────

AUTH_USER_MODEL = "accounts.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LOGIN_URL = "/administration/login/"
LOGIN_REDIRECT_URL = "/administration/"
LOGOUT_REDIRECT_URL = "/"

# ─── Internationalisation ─────────────────────────────────────────────────────

LANGUAGE_CODE = "en-gb"
TIME_ZONE = "Africa/Nairobi"
USE_I18N = True
USE_TZ = True

# ─── Static files ─────────────────────────────────────────────────────────────

STATIC_URL = "/static/"
STATICFILES_DIRS = [
    BASE_DIR / "static" / "src",
    BASE_DIR / "static" / "dist",
    ("images", BASE_DIR / "static" / "images"),
]
STATIC_ROOT = BASE_DIR / "staticfiles"

# Use simple storage in base; production.py overrides this
STATICFILES_STORAGE = "django.contrib.staticfiles.storage.StaticFilesStorage"

# ─── Media files ─────────────────────────────────────────────────────────────

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Private document storage — never served directly
PRIVATE_STORAGE_ROOT = BASE_DIR / "private_storage"

# ─── Default primary key ──────────────────────────────────────────────────────

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ─── Site information ─────────────────────────────────────────────────────────

SITE_NAME = os.environ.get("SITE_NAME", "Kitale Capital")
SITE_URL = os.environ.get("SITE_URL", "http://localhost:8000")

# ─── Email defaults ───────────────────────────────────────────────────────────

DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "Kitale Capital <noreply@kitalecapital.co.ke>")
SERVER_EMAIL = DEFAULT_FROM_EMAIL

# ─── Security defaults ───────────────────────────────────────────────────────

# ─── Internal notification recipients ────────────────────────────────────────
# Comma-separated list of staff email addresses to notify on new applications,
# tickets, and enquiries. Leave blank to suppress internal alerts.
INTERNAL_NOTIFICATION_EMAILS = os.environ.get("INTERNAL_NOTIFICATION_EMAILS", "")
INTERNAL_NOTIFICATION_EMAIL = os.environ.get("INTERNAL_NOTIFICATION_EMAIL", "")

# ─── SMS ─────────────────────────────────────────────────────────────────────

SMS_API_KEY = os.environ.get("SMS_API_KEY", "")
SMS_SENDER_ID = os.environ.get("SMS_SENDER_ID", "")
AT_USERNAME = os.environ.get("AT_USERNAME", "")
AT_API_KEY = os.environ.get("AT_API_KEY", "")

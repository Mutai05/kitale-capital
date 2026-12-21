from django.urls import path, include
from django.contrib.auth.views import (
    PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView,
)
from . import views, admin_views, staff_views
from . import totp_views

app_name = "administration"

urlpatterns = [
    path("login/", views.administration_login, name="login"),
    path("logout/", views.administration_logout, name="logout"),
    path("", views.administration_dashboard, name="dashboard"),

    # Password reset (Django built-ins with custom templates)
    path("password-reset/", PasswordResetView.as_view(
        template_name="administration/auth/password_reset.html",
        email_template_name="administration/auth/password_reset_email.txt",
        success_url="/administration/password-reset/sent/",
    ), name="password_reset"),
    path("password-reset/sent/", PasswordResetDoneView.as_view(
        template_name="administration/auth/password_reset_done.html",
    ), name="password_reset_done"),
    path("password-reset/<uidb64>/<token>/", PasswordResetConfirmView.as_view(
        template_name="administration/auth/password_reset_confirm.html",
        success_url="/administration/login/",
    ), name="password_reset_confirm"),

    # Applications
    path("applications/", admin_views.applications_list, name="applications_list"),
    path("applications/<int:pk>/", admin_views.application_detail, name="applications_detail"),
    path("documents/<int:pk>/download/", admin_views.application_document_download, name="document_download"),

    # Customers
    path("crm/", admin_views.customers_list, name="customers_list"),
    path("crm/<int:pk>/", admin_views.customer_detail, name="customers_detail"),

    # Products
    path("products/", admin_views.products_list, name="products_list"),
    path("products/categories/", admin_views.product_categories, name="product_categories"),
    path("products/new/", admin_views.products_create, name="products_create"),
    path("products/<int:pk>/", admin_views.products_edit, name="products_edit"),
    path("campaigns/", include(("apps.marketing.admin_urls", "campaigns"), namespace="campaigns")),

    # Support
    path("support/", admin_views.support_list, name="support_list"),
    path("support/<int:pk>/", admin_views.ticket_detail, name="ticket_detail"),
    path("complaints/", include(("apps.support.admin_urls", "complaints"), namespace="complaints")),
    path("tasks/", include(("apps.tasks.urls", "tasks"), namespace="tasks")),

    # 2FA
    path("2fa/", totp_views.totp_verify, name="totp_verify"),
    path("security/2fa/", totp_views.totp_setup, name="totp_setup"),

    # Staff management
    path("staff/", staff_views.staff_list, name="staff_list"),
    path("staff/new/", staff_views.staff_create, name="staff_create"),
    path("staff/<int:pk>/", staff_views.staff_edit, name="staff_edit"),

    # Branches
    path("branches/", admin_views.branches_list, name="branches_list"),
    path("branches/new/", admin_views.branch_create, name="branch_create"),
    path("branches/<int:pk>/", admin_views.branch_edit, name="branch_edit"),

    # Reports registration is in root urls.py
    path("enquiries/", admin_views.enquiries_list, name="enquiries_list"),
    path("enquiries/<int:pk>/", admin_views.enquiry_detail, name="enquiries_detail"),
]

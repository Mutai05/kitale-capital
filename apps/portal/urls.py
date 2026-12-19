from django.urls import path
from . import views

app_name = "portal"

urlpatterns = [
    # Auth
    path("", views.portal_dashboard, name="dashboard"),
    path("login/", views.portal_login, name="login"),
    path("logout/", views.portal_logout, name="logout"),
    path("register/", views.portal_register, name="register"),
    path("register/verify/", views.portal_register_verify, name="register_verify"),
    path("password-reset/", views.portal_password_reset_request, name="password_reset"),
    path("password-reset/confirm/", views.portal_password_reset_confirm, name="password_reset_confirm"),

    # Applications
    path("applications/", views.portal_applications, name="applications"),
    path("applications/<str:reference>/", views.portal_application_detail, name="application_detail"),

    # Support
    path("support/", views.portal_tickets, name="tickets"),
    path("support/new/", views.portal_ticket_submit, name="ticket_submit"),
    path("support/<str:reference>/", views.portal_ticket_detail, name="ticket_detail"),

    # Profile
    path("profile/", views.portal_profile, name="profile"),
]

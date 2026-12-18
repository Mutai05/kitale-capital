from django.urls import path
from . import views

# No app_name — these names are unique enough to avoid collisions
urlpatterns = [
    path("", views.overview, name="reports_overview"),
    path("applications/", views.applications_report, name="reports_applications"),
    path("customers/", views.customers_report, name="reports_customers"),
    path("support/", views.support_report, name="reports_support"),
    path("audit/", views.audit_log, name="reports_audit"),
    path("notifications/", views.notification_log, name="reports_notifications"),
]

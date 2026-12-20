from django.urls import path
from . import views

app_name = "support"

urlpatterns = [
    path("", views.support_view, name="support"),
    path("complaint/", views.complaint_submit, name="complaint"),
    path("thank-you/", views.support_success, name="success"),
]

from django.urls import path
from . import views

app_name = "support"

urlpatterns = [
    path("", views.support_view, name="support"),
    path("thank-you/", views.support_success, name="success"),
]

from django.urls import path

from . import views

app_name = "marketing"

urlpatterns = [
    path("", views.public_campaigns, name="campaigns"),
]

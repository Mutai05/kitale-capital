from django.urls import path

from . import admin_views

app_name = "complaints"

urlpatterns = [
    path("", admin_views.complaints_list, name="list"),
    path("<int:pk>/", admin_views.complaint_detail, name="detail"),
]

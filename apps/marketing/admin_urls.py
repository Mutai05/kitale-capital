from django.urls import path

from . import admin_views

app_name = "campaigns"

urlpatterns = [
    path("", admin_views.campaign_list, name="list"),
    path("new/", admin_views.campaign_create, name="create"),
    path("<int:pk>/", admin_views.campaign_detail, name="detail"),
    path("<int:pk>/edit/", admin_views.campaign_edit, name="edit"),
]

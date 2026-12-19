from django.urls import path
from . import views
from .step4_view import apply_step4

app_name = "applications"

urlpatterns = [
    path("", views.apply_start, name="start"),
    path("step/2/", views.apply_step2, name="step2"),
    path("step/3/", views.apply_step3, name="step3"),
    path("step/4/", apply_step4, name="step4"),
    path("step/5/", views.apply_step5, name="step5"),
    path("review/", views.apply_review, name="review"),
    path("received/<str:reference>/", views.apply_confirmation, name="confirmation"),
    path("<slug:slug>/", views.apply_start, name="start_with_product"),
]

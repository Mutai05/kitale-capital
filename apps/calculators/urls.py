from django.urls import path
from . import views

app_name = "calculators"

urlpatterns = [
    path("", views.CalculatorPageView.as_view(), name="calculator"),
    path("estimate/", views.calculator_estimate, name="estimate"),
]

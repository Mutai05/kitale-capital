from django.urls import path
from . import views

app_name = "products"

urlpatterns = [
    path("pricing/", views.ProductPricingView.as_view(), name="pricing"),
    path("", views.ProductListView.as_view(), name="list"),
    path("<slug:slug>/", views.ProductDetailView.as_view(), name="detail"),
]

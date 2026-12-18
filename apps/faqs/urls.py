from django.urls import path
from . import views

app_name = "faqs"

urlpatterns = [
    path("", views.FAQListView.as_view(), name="list"),
    path("search/", views.faq_search, name="search"),
]

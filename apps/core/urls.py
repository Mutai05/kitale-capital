from django.urls import path
from . import views
from apps.marketing.views import newsletter_unsubscribe

app_name = "core"

urlpatterns = [
    path("", views.HomepageView.as_view(), name="home"),
    path("about/", views.AboutView.as_view(), name="about"),
    path("corporate-responsibility/", views.CSRView.as_view(), name="csr"),
    path("how-to-apply/", views.HowToApplyView.as_view(), name="how_to_apply"),
    path("newsletter/subscribe/", views.newsletter_subscribe, name="newsletter_subscribe"),
    path(
        "newsletter/unsubscribe/<uuid:token>/",
        newsletter_unsubscribe,
        name="newsletter_unsubscribe",
    ),
]

from django.urls import path
from . import views

app_name = "cms"

urlpatterns = [
    path("login/", views.cms_login, name="login"),
    path("logout/", views.cms_logout, name="logout"),
    path("", views.cms_dashboard, name="dashboard"),

    # Pages
    path("pages/", views.cms_pages, name="pages"),
    path("pages/new/", views.cms_page_create, name="page_create"),
    path("pages/<int:pk>/", views.cms_page_edit, name="page_edit"),

    # Articles
    path("news/", views.cms_articles, name="articles"),
    path("news/<int:pk>/status/", views.cms_article_publish, name="article_publish"),
    path("news/<int:pk>/edit/", views.cms_article_edit, name="article_edit"),
    path("news/new/", views.cms_article_create, name="article_create"),
    path("homepage/", views.cms_homepage, name="homepage"),
    path("navigation/", views.cms_navigation, name="navigation"),
    path("navigation/<int:pk>/items/", views.cms_navigation_items, name="navigation_items"),
    path(
        "navigation/<int:pk>/items/<int:item_pk>/edit/",
        views.cms_navigation_item_edit,
        name="navigation_item_edit",
    ),
    path("redirects/", views.cms_redirects, name="redirects"),
    path("banners/", views.cms_banners, name="banners"),
    path("banners/<int:pk>/edit/", views.cms_banner_edit, name="banner_edit"),
    path("faqs/", views.cms_faqs, name="faqs"),
    path("faqs/<int:pk>/edit/", views.cms_faq_edit, name="faq_edit"),
    path("testimonials/", views.cms_testimonials, name="testimonials"),
    path("testimonials/<int:pk>/edit/", views.cms_testimonial_edit, name="testimonial_edit"),
    path("newsletter/", views.cms_newsletter, name="newsletter"),
    path("newsletter/send/", views.cms_newsletter_send, name="newsletter_send"),
]

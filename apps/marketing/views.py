from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.generic import ListView

from .models import NewsletterSubscriber, Testimonial


class TestimonialListView(ListView):
    template_name = "public/marketing/testimonials.html"
    context_object_name = "testimonials"
    paginate_by = 9

    def get_queryset(self):
        return Testimonial.objects.filter(
            is_active=True,
            consent_confirmed=True,
        ).select_related("product").order_by("display_order", "-created_at")


def newsletter_unsubscribe(request, token):
    subscriber = get_object_or_404(NewsletterSubscriber, unsubscribe_token=token)
    if request.method == "POST":
        if subscriber.is_active:
            subscriber.is_active = False
            subscriber.unsubscribed_at = timezone.now()
            subscriber.save(update_fields=["is_active", "unsubscribed_at"])
        return render(request, "public/marketing/unsubscribed.html", {
            "subscriber": subscriber,
            "unsubscribed": True,
        })
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET", "POST"])
    return render(request, "public/marketing/unsubscribe_confirm.html", {
        "subscriber": subscriber,
    })

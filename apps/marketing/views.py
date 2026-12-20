from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from .models import Campaign, NewsletterSubscriber


def public_campaigns(request):
    Campaign.objects.filter(
        status=Campaign.Status.PUBLISHED,
        end_at__lte=timezone.now(),
    ).update(status=Campaign.Status.ENDED, updated_at=timezone.now())
    campaigns = Campaign.objects.filter(
        status=Campaign.Status.PUBLISHED,
        start_at__lte=timezone.now(),
        end_at__gt=timezone.now(),
    ).select_related("product")
    return render(request, "public/marketing/campaigns.html", {
        "campaigns": campaigns,
    })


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

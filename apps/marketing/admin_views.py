from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.audit.services import log_action
from apps.products.models import Product

from .forms import CampaignForm
from .models import Campaign


CAMPAIGN_EDIT_ROLES = {
    User.Role.MARKETING_MANAGER,
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
}
CAMPAIGN_REVIEW_ROLES = {
    User.Role.SUPER_ADMIN,
    User.Role.SYSTEM_ADMIN,
}


def _require_campaign_staff(request):
    if not request.user.is_authenticated or not getattr(request.user, "is_admin_user", False):
        return redirect("administration:login")
    return None


def _expire_campaigns():
    Campaign.objects.filter(
        status=Campaign.Status.PUBLISHED,
        end_at__lte=timezone.now(),
    ).update(status=Campaign.Status.ENDED, updated_at=timezone.now())


def campaign_list(request):
    guard = _require_campaign_staff(request)
    if guard:
        return guard
    _expire_campaigns()
    status = request.GET.get("status", "")
    campaigns = Campaign.objects.select_related("product", "created_by", "reviewed_by")
    if status in dict(Campaign.Status.choices):
        campaigns = campaigns.filter(status=status)
    return render(request, "administration/campaigns/list.html", {
        "campaigns": campaigns[:100],
        "status_choices": Campaign.Status.choices,
        "status_filter": status,
        "can_create": request.user.is_superuser or request.user.role in CAMPAIGN_EDIT_ROLES,
    })


def campaign_create(request):
    guard = _require_campaign_staff(request)
    if guard:
        return guard
    if not request.user.is_superuser and request.user.role not in CAMPAIGN_EDIT_ROLES:
        messages.error(request, "You may not create marketing campaigns.")
        return redirect("administration:campaigns:list")

    if request.method == "POST":
        form = CampaignForm(request.POST, request.FILES)
        if form.is_valid():
            campaign = form.save(commit=False)
            campaign.created_by = request.user
            campaign.status = (
                Campaign.Status.PENDING_REVIEW
                if request.POST.get("action") == "submit_for_review"
                else Campaign.Status.DRAFT
            )
            campaign.save()
            log_action(
                user=request.user,
                action=AuditLog.Action.CREATE,
                description=f"Marketing campaign created: {campaign.name}",
                obj=campaign,
                request=request,
            )
            messages.success(request, "Campaign saved.")
            return redirect("administration:campaigns:detail", pk=campaign.pk)
    else:
        form = CampaignForm()
    return render(request, "administration/campaigns/form.html", {
        "form": form,
        "is_create": True,
    })


def campaign_edit(request, pk):
    guard = _require_campaign_staff(request)
    if guard:
        return guard
    campaign = get_object_or_404(Campaign, pk=pk)
    can_edit = (
        request.user.is_superuser
        or (
            request.user.role in CAMPAIGN_EDIT_ROLES
            and campaign.created_by_id == request.user.pk
            and campaign.status in {Campaign.Status.DRAFT, Campaign.Status.REJECTED}
        )
    )
    if not can_edit:
        messages.error(request, "Only the campaign owner may edit a draft or returned campaign.")
        return redirect("administration:campaigns:detail", pk=campaign.pk)

    if request.method == "POST":
        form = CampaignForm(request.POST, request.FILES, instance=campaign)
        if form.is_valid():
            campaign = form.save(commit=False)
            campaign.status = (
                Campaign.Status.PENDING_REVIEW
                if request.POST.get("action") == "submit_for_review"
                else Campaign.Status.DRAFT
            )
            campaign.reviewed_by = None
            campaign.reviewed_at = None
            campaign.review_notes = ""
            campaign.save()
            log_action(
                user=request.user,
                action=AuditLog.Action.UPDATE,
                description=f"Marketing campaign updated: {campaign.name}",
                obj=campaign,
                request=request,
            )
            messages.success(request, "Campaign changes saved.")
            return redirect("administration:campaigns:detail", pk=campaign.pk)
    else:
        form = CampaignForm(instance=campaign)
    return render(request, "administration/campaigns/form.html", {
        "form": form,
        "campaign": campaign,
        "is_create": False,
    })


def campaign_detail(request, pk):
    guard = _require_campaign_staff(request)
    if guard:
        return guard
    _expire_campaigns()
    campaign = get_object_or_404(
        Campaign.objects.select_related("product", "created_by", "reviewed_by"),
        pk=pk,
    )
    can_review = (
        request.user.is_superuser or request.user.role in CAMPAIGN_REVIEW_ROLES
    ) and campaign.created_by_id != request.user.pk

    if request.method == "POST":
        action = request.POST.get("action")
        if action in {"approve", "reject"}:
            if not can_review:
                messages.error(request, "Only an independent system administrator may review this campaign.")
            elif campaign.status != Campaign.Status.PENDING_REVIEW:
                messages.error(request, "Only pending campaigns can be reviewed.")
            elif action == "reject" and not request.POST.get("review_notes", "").strip():
                messages.error(request, "Provide a reason when returning a campaign for revision.")
            else:
                campaign.reviewed_by = request.user
                campaign.reviewed_at = timezone.now()
                campaign.review_notes = request.POST.get("review_notes", "").strip()
                campaign.status = (
                    Campaign.Status.APPROVED
                    if action == "approve"
                    else Campaign.Status.REJECTED
                )
                campaign.save(update_fields=[
                    "reviewed_by", "reviewed_at", "review_notes", "status", "updated_at",
                ])
                log_action(
                    user=request.user,
                    action=AuditLog.Action.STATUS_CHANGE,
                    description=f"Campaign {campaign.name} {campaign.get_status_display().lower()}",
                    obj=campaign,
                    request=request,
                )
                messages.success(request, f"Campaign {campaign.get_status_display().lower()}.")
        elif action == "publish":
            if not can_review:
                messages.error(request, "Only an authorised publisher may publish campaigns.")
            elif campaign.status != Campaign.Status.APPROVED:
                messages.error(request, "A campaign must be approved before it can be published.")
            elif campaign.product and campaign.product.status != Product.Status.PUBLISHED:
                messages.error(request, "The associated product must be published before this campaign.")
            elif campaign.end_at <= timezone.now():
                messages.error(request, "An expired campaign cannot be published.")
            else:
                campaign.status = Campaign.Status.PUBLISHED
                campaign.published_at = timezone.now()
                campaign.save(update_fields=["status", "published_at", "updated_at"])
                log_action(
                    user=request.user,
                    action=AuditLog.Action.STATUS_CHANGE,
                    description=f"Campaign published: {campaign.name}",
                    obj=campaign,
                    request=request,
                )
                messages.success(request, "Campaign published or scheduled.")
        elif action == "archive":
            if not can_review:
                messages.error(request, "Only an authorised publisher may archive campaigns.")
            elif campaign.status not in {Campaign.Status.PUBLISHED, Campaign.Status.ENDED, Campaign.Status.APPROVED}:
                messages.error(request, "Only approved or previously published campaigns can be archived.")
            else:
                campaign.status = Campaign.Status.ARCHIVED
                campaign.save(update_fields=["status", "updated_at"])
                log_action(
                    user=request.user,
                    action=AuditLog.Action.STATUS_CHANGE,
                    description=f"Campaign archived: {campaign.name}",
                    obj=campaign,
                    request=request,
                )
                messages.success(request, "Campaign archived.")
        return redirect("administration:campaigns:detail", pk=campaign.pk)

    return render(request, "administration/campaigns/detail.html", {
        "campaign": campaign,
        "can_review": can_review,
        "can_edit": (
            request.user.is_superuser
            or (
                request.user.role in CAMPAIGN_EDIT_ROLES
                and campaign.created_by_id == request.user.pk
                and campaign.status in {Campaign.Status.DRAFT, Campaign.Status.REJECTED}
            )
        ),
    })

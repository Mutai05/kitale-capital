from django.shortcuts import render, redirect
from django.contrib import messages
from apps.customers.models import Customer
from apps.core.services import generate_reference
from .forms import PublicComplaintForm, SupportForm
from .models import FormalComplaint, SupportMessage, SupportTicket


def support_view(request):
    from apps.core.ratelimit import rate_limit, rate_limit_response
    if request.method == "POST" and rate_limit(request, "support", limit=5, window=120):
        return rate_limit_response("the support form")
    if request.method == "POST":
        form = SupportForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            related_application = cd.get("related_application")
            customer = (
                related_application.customer
                if related_application and related_application.customer_id
                else Customer.objects.filter(phone=cd["phone"]).first()
            )
            ticket = SupportTicket(
                name=cd["name"], phone=cd["phone"], email=cd.get("email", ""),
                category=cd["category"], subject=cd["subject"], description=cd["description"],
                customer=customer,
                related_application=related_application,
            )
            ticket.reference = generate_reference("KC-TKT", SupportTicket)
            ticket.save()
            SupportMessage.objects.create(
                ticket=ticket,
                is_customer_message=True,
                content=cd["description"],
            )
            from apps.support.services import register_ticket_workflows
            register_ticket_workflows(ticket)
            from apps.notifications.services_extra import (
                send_ticket_acknowledgement, notify_staff_new_ticket,
            )
            from apps.notifications.sms import send_ticket_sms
            send_ticket_acknowledgement(ticket)
            send_ticket_sms(ticket)
            notify_staff_new_ticket(ticket)
            messages.success(request, f"Your support request has been received. Reference: {ticket.reference}")
            return redirect("support:success")
    else:
        form = SupportForm()
    return render(request, "public/support/support.html", {"form": form})


def support_success(request):
    return render(request, "public/support/success.html")


def complaint_submit(request):
    from apps.core.ratelimit import rate_limit, rate_limit_response
    if request.method == "POST" and rate_limit(request, "complaint", limit=5, window=120):
        return rate_limit_response("the complaints form")

    if request.method == "POST":
        form = PublicComplaintForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            related_application = cd.get("related_application")
            customer = (
                related_application.customer
                if related_application and related_application.customer_id
                else Customer.objects.filter(phone=cd["phone"]).first()
            )
            ticket = SupportTicket.objects.create(
                reference=generate_reference("KC-TKT", SupportTicket),
                customer=customer,
                related_application=related_application,
                name=cd["name"],
                phone=cd["phone"],
                email=cd.get("email", ""),
                category=SupportTicket.Category.COMPLAINT,
                subject=cd["subject"],
                description=cd["description"],
            )
            complaint, _ = FormalComplaint.objects.get_or_create(
                ticket=ticket,
                defaults={"category": cd["category"]},
            )
            SupportMessage.objects.create(
                ticket=ticket,
                is_customer_message=True,
                content=cd["description"],
            )
            from apps.support.services import register_ticket_workflows
            register_ticket_workflows(ticket)
            complaint.category = cd["category"]
            complaint.save(update_fields=["category", "updated_at"])
            from apps.notifications.services_extra import (
                notify_staff_new_ticket,
                send_ticket_acknowledgement,
            )
            from apps.notifications.sms import send_ticket_sms
            send_ticket_acknowledgement(ticket)
            send_ticket_sms(ticket)
            notify_staff_new_ticket(ticket)
            messages.success(
                request,
                f"Your formal complaint has been received. Reference: {ticket.reference}",
            )
            return redirect("support:success")
    else:
        form = PublicComplaintForm()
    return render(request, "public/support/complaint.html", {"form": form})

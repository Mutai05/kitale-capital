from django import forms as django_forms
from django.shortcuts import render, redirect
from django.contrib import messages
from apps.core.services import generate_reference
from .models import SupportTicket


class SupportForm(django_forms.Form):
    name = django_forms.CharField(max_length=200, widget=django_forms.TextInput(attrs={"class": "input input-bordered w-full"}))
    phone = django_forms.CharField(max_length=20, widget=django_forms.TextInput(attrs={"class": "input input-bordered w-full"}))
    email = django_forms.EmailField(required=False, widget=django_forms.EmailInput(attrs={"class": "input input-bordered w-full"}))
    category = django_forms.ChoiceField(choices=SupportTicket.Category.choices, widget=django_forms.Select(attrs={"class": "select select-bordered w-full"}))
    subject = django_forms.CharField(max_length=300, widget=django_forms.TextInput(attrs={"class": "input input-bordered w-full"}))
    description = django_forms.CharField(widget=django_forms.Textarea(attrs={"class": "textarea textarea-bordered w-full", "rows": 5}))
    related_reference = django_forms.CharField(max_length=30, required=False, widget=django_forms.TextInput(attrs={"class": "input input-bordered w-full", "placeholder": "KC-APP-... (optional)"}))


def support_view(request):
    from apps.core.ratelimit import rate_limit, rate_limit_response
    if request.method == "POST" and rate_limit(request, "support", limit=5, window=120):
        return rate_limit_response("the support form")
    if request.method == "POST":
        form = SupportForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            ticket = SupportTicket(
                name=cd["name"], phone=cd["phone"], email=cd.get("email", ""),
                category=cd["category"], subject=cd["subject"], description=cd["description"],
            )
            ticket.reference = generate_reference("KC-TKT", SupportTicket)
            ticket.save()
            from apps.notifications.services_extra import (
                send_ticket_acknowledgement, notify_staff_new_ticket,
            )
            send_ticket_acknowledgement(ticket)
            notify_staff_new_ticket(ticket)
            messages.success(request, f"Your support request has been received. Reference: {ticket.reference}")
            return redirect("support:success")
    else:
        form = SupportForm()
    return render(request, "public/support/support.html", {"form": form})


def support_success(request):
    return render(request, "public/support/success.html")

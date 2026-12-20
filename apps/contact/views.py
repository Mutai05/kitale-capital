"""contact/views.py"""
from django import forms as django_forms
from django.shortcuts import render, redirect
from django.contrib import messages
from apps.branches.models import Branch
from apps.core.services import generate_reference, get_client_ip
from .models import ContactEnquiry


class ContactForm(django_forms.Form):
    # Honeypot — must stay empty; bots fill it in
    website_url = django_forms.CharField(required=False, widget=django_forms.TextInput(attrs={"style": "display:none;", "tabindex": "-1", "autocomplete": "off"}))
    full_name = django_forms.CharField(max_length=200, widget=django_forms.TextInput(attrs={
        "class": "input input-bordered w-full",
        "autocomplete": "name",
    }))
    phone = django_forms.CharField(max_length=20, widget=django_forms.TextInput(attrs={
        "class": "input input-bordered w-full",
        "type": "tel",
        "inputmode": "tel",
        "autocomplete": "tel",
    }))
    email = django_forms.EmailField(required=False, widget=django_forms.EmailInput(attrs={
        "class": "input input-bordered w-full",
        "autocomplete": "email",
    }))
    category = django_forms.ChoiceField(choices=ContactEnquiry.Category.choices, widget=django_forms.Select(attrs={"class": "select select-bordered w-full"}))
    subject = django_forms.CharField(max_length=300, widget=django_forms.TextInput(attrs={"class": "input input-bordered w-full"}))
    message = django_forms.CharField(widget=django_forms.Textarea(attrs={"class": "textarea textarea-bordered w-full", "rows": 5}))
    preferred_branch = django_forms.ModelChoiceField(queryset=Branch.objects.filter(is_active=True), required=False, empty_label="Select branch (optional)", widget=django_forms.Select(attrs={"class": "select select-bordered w-full"}))
    privacy_acknowledged = django_forms.BooleanField(widget=django_forms.CheckboxInput(attrs={"class": "checkbox"}))


def contact_view(request):
    from apps.core.ratelimit import rate_limit, rate_limit_response
    if request.method == "POST" and rate_limit(request, "contact", limit=5, window=120):
        return rate_limit_response("the contact form")

    # Pre-select branch if ?branch=<pk> is passed (from branch detail page)
    initial = {}
    branch_pk = request.GET.get("branch", "").strip()
    if branch_pk.isdecimal():
        branch_obj = Branch.objects.filter(pk=branch_pk, is_active=True).first()
        if branch_obj:
            initial["preferred_branch"] = branch_obj
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            if form.cleaned_data.get("website_url"):
                # Honeypot triggered — silently redirect without saving
                return redirect("contact:success")
            cd = form.cleaned_data
            enquiry = ContactEnquiry(
                full_name=cd["full_name"], phone=cd["phone"], email=cd.get("email", ""),
                category=cd["category"], subject=cd["subject"], message=cd["message"],
                preferred_branch=cd.get("preferred_branch"),
                privacy_acknowledged=cd["privacy_acknowledged"],
            )
            enquiry.reference = generate_reference("KC-ENQ", ContactEnquiry)
            enquiry.save()
            from apps.tasks.services import create_enquiry_response_task
            create_enquiry_response_task(enquiry)
            from apps.notifications.services_extra import (
                send_contact_acknowledgement, notify_staff_new_enquiry,
            )
            send_contact_acknowledgement(enquiry)
            notify_staff_new_enquiry(enquiry)
            messages.success(request, f"Thank you! Your enquiry has been received. Reference: {enquiry.reference}")
            return redirect("contact:success")
    else:
        form = ContactForm(initial=initial)

    return render(request, "public/contact/contact.html", {
        "form": form,
        "selected_branch_name": initial.get("preferred_branch", {}).name if initial.get("preferred_branch") else None,
    })


def contact_success(request):
    return render(request, "public/contact/success.html")

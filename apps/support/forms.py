"""support/forms.py — public ticket submission and staff conversation forms."""

from django import forms
from .models import SupportTicket


class SupportForm(forms.Form):
    name = forms.CharField(max_length=200, widget=forms.TextInput(attrs={"class": "input input-bordered w-full"}))
    phone = forms.CharField(max_length=20, widget=forms.TextInput(attrs={"class": "input input-bordered w-full"}))
    email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={"class": "input input-bordered w-full"}))
    category = forms.ChoiceField(choices=SupportTicket.Category.choices, widget=forms.Select(attrs={"class": "select select-bordered w-full"}))
    subject = forms.CharField(max_length=300, widget=forms.TextInput(attrs={"class": "input input-bordered w-full"}))
    description = forms.CharField(widget=forms.Textarea(attrs={"class": "textarea textarea-bordered w-full", "rows": 5}))
    related_reference = forms.CharField(max_length=30, required=False, widget=forms.TextInput(attrs={"class": "input input-bordered w-full", "placeholder": "KC-APP-... (optional)"}))


class TicketReplyForm(forms.Form):
    """Staff reply visible to the customer."""

    message = forms.CharField(
        widget=forms.Textarea(attrs={"class": "textarea textarea-bordered w-full text-sm", "rows": 3}),
    )


class InternalNoteForm(forms.Form):
    """Internal note — never rendered to the customer."""

    note = forms.CharField(
        widget=forms.Textarea(attrs={"class": "textarea textarea-bordered w-full text-sm", "rows": 2}),
    )

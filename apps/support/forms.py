"""support/forms.py — public ticket submission and staff conversation forms."""

from django import forms
from apps.accounts.models import User
from apps.applications.models import LoanApplication
from apps.core.forms import AccessibleErrorMixin
from .models import FormalComplaint, SupportTicket


class SupportForm(AccessibleErrorMixin, forms.Form):
    name = forms.CharField(max_length=200, widget=forms.TextInput(attrs={"class": "input input-bordered w-full"}))
    phone = forms.CharField(max_length=20, widget=forms.TextInput(attrs={"class": "input input-bordered w-full"}))
    email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={"class": "input input-bordered w-full"}))
    category = forms.ChoiceField(choices=SupportTicket.Category.choices, widget=forms.Select(attrs={"class": "select select-bordered w-full"}))
    subject = forms.CharField(max_length=300, widget=forms.TextInput(attrs={"class": "input input-bordered w-full"}))
    description = forms.CharField(widget=forms.Textarea(attrs={"class": "textarea textarea-bordered w-full", "rows": 5}))
    related_reference = forms.CharField(max_length=30, required=False, widget=forms.TextInput(attrs={"class": "input input-bordered w-full", "placeholder": "KC-APP-... (optional)"}))

    def clean(self):
        cleaned = super().clean()
        reference = cleaned.get("related_reference")
        if not reference:
            return cleaned

        application = LoanApplication.objects.filter(reference=reference).select_related("customer").first()
        if application is None:
            self.add_error("related_reference", "No application was found for that reference.")
        elif application.phone != cleaned.get("phone"):
            self.add_error("related_reference", "The phone number does not match that application.")
        else:
            cleaned["related_application"] = application
        return cleaned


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


class ComplaintDetailsForm(forms.ModelForm):
    class Meta:
        model = FormalComplaint
        fields = (
            "category",
            "responsible_department",
            "investigating_officer",
            "investigation_details",
        )
        widgets = {
            "investigation_details": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, ticket, user, **kwargs):
        super().__init__(*args, **kwargs)
        officers = User.objects.filter(
            is_active=True,
            role__in=[
                User.Role.CUSTOMER_SUPPORT,
                User.Role.BRANCH_MANAGER,
                User.Role.SUPER_ADMIN,
                User.Role.SYSTEM_ADMIN,
            ],
        )
        if ticket.branch_id:
            officers = officers.filter(branch_id=ticket.branch_id)
        self.fields["investigating_officer"].queryset = officers.order_by("first_name", "last_name")
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "input input-bordered w-full")
        self.fields["investigation_details"].widget.attrs["class"] = "textarea textarea-bordered w-full"


class ComplaintEscalationForm(forms.Form):
    to_department = forms.CharField(max_length=120)
    reason = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}))


class ComplaintResolutionForm(forms.Form):
    resolution = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}))


class PublicComplaintForm(AccessibleErrorMixin, forms.Form):
    name = forms.CharField(max_length=200)
    phone = forms.CharField(max_length=20)
    email = forms.EmailField(required=False)
    category = forms.ChoiceField(choices=FormalComplaint.Category.choices)
    subject = forms.CharField(max_length=300)
    description = forms.CharField(widget=forms.Textarea(attrs={"rows": 6}))
    related_reference = forms.CharField(max_length=30, required=False)

    def clean(self):
        cleaned = super().clean()
        reference = cleaned.get("related_reference")
        if not reference:
            return cleaned
        application = LoanApplication.objects.filter(reference=reference).select_related("customer").first()
        if application is None:
            self.add_error("related_reference", "No application was found for that reference.")
        elif application.phone != cleaned.get("phone"):
            self.add_error("related_reference", "The phone number does not match that application.")
        else:
            cleaned["related_application"] = application
        return cleaned

"""applications/forms.py — Multi-step application form."""

from decimal import Decimal
from django import forms
from apps.core.forms import AccessibleErrorMixin
from apps.products.models import Product
from apps.branches.models import Branch


class ApplicationProductChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, product):
        unit = product.get_term_unit_display().lower()
        if product.minimum_amount > 0 and product.maximum_amount >= product.minimum_amount:
            amount_range = (
                f"KES {product.minimum_amount:,.2f}–"
                f"KES {product.maximum_amount:,.2f}"
            )
        else:
            amount_range = "amount range not published"
        return (
            f"{product.name} — {amount_range} · "
            f"{product.minimum_term}-{product.maximum_term} {unit}"
        )


class ApplicationStep1Form(AccessibleErrorMixin, forms.Form):
    """Step 1: Product selection."""
    product = ApplicationProductChoiceField(
        queryset=Product.objects.filter(status=Product.Status.PUBLISHED),
        empty_label="Select a financing product",
        widget=forms.Select(attrs={"class": "kc-select w-full"}),
    )
    requested_amount = forms.DecimalField(
        max_digits=14, decimal_places=2, min_value=Decimal("1"),
        help_text="Enter an amount within the selected product's displayed KES range.",
        widget=forms.NumberInput(attrs={"class": "kc-input w-full", "placeholder": "e.g. 100000"}),
    )
    repayment_period = forms.IntegerField(
        min_value=1,
        help_text="Choose a period within the selected product's available term.",
        widget=forms.NumberInput(attrs={
            "class": "kc-input w-full",
            "placeholder": "Number of periods",
        }),
    )
    loan_purpose = forms.CharField(
        max_length=500, required=False,
        widget=forms.TextInput(attrs={"class": "kc-input w-full", "placeholder": "Brief purpose"}),
    )
    preferred_branch = forms.ModelChoiceField(
        queryset=Branch.objects.filter(is_active=True),
        empty_label="Select preferred branch (optional)",
        required=False,
        widget=forms.Select(attrs={"class": "kc-select w-full"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        product_id = (
            self.data.get(self.add_prefix("product"))
            if self.is_bound
            else self.initial.get("product")
        )
        if str(product_id or "").isdecimal():
            product = self.fields["product"].queryset.filter(pk=product_id).first()
            if product:
                unit = product.get_term_unit_display().lower()
                self.fields["repayment_period"].label = f"Repayment period ({unit})"
                self.fields["repayment_period"].widget.attrs["placeholder"] = unit.title()

    def clean(self):
        cleaned = super().clean()
        product = cleaned.get("product")
        amount = cleaned.get("requested_amount")
        period = cleaned.get("repayment_period")
        if product and amount:
            if amount < product.minimum_amount:
                self.add_error("requested_amount", f"Minimum amount for {product.name} is KES {product.minimum_amount:,.0f}.")
            if amount > product.maximum_amount:
                self.add_error("requested_amount", f"Maximum amount for {product.name} is KES {product.maximum_amount:,.0f}.")
        if product and period:
            unit = product.get_term_unit_display().lower()
            if period < product.minimum_term:
                self.add_error(
                    "repayment_period",
                    f"Minimum term is {product.minimum_term} {unit}.",
                )
            if period > product.maximum_term:
                self.add_error(
                    "repayment_period",
                    f"Maximum term is {product.maximum_term} {unit}.",
                )
        return cleaned


class ApplicationStep2Form(AccessibleErrorMixin, forms.Form):
    """Step 2: Personal information."""
    first_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"class": "kc-input w-full", "placeholder": "First name", "autocomplete": "given-name"}),
    )
    middle_name = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={"class": "kc-input w-full", "placeholder": "Middle name (optional)"}),
    )
    last_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"class": "kc-input w-full", "placeholder": "Last name", "autocomplete": "family-name"}),
    )
    phone = forms.CharField(
        max_length=20,
        widget=forms.TelInput(attrs={"class": "kc-input w-full", "placeholder": "07XXXXXXXX", "autocomplete": "tel", "inputmode": "tel"}),
    )
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={"class": "kc-input w-full", "placeholder": "email@example.com (optional)", "autocomplete": "email"}),
    )
    county = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"class": "kc-input w-full", "placeholder": "County"}),
    )
    town = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"class": "kc-input w-full", "placeholder": "Town"}),
    )
    address = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"class": "kc-textarea w-full", "rows": 2, "placeholder": "Physical address (optional)"}),
    )


class ApplicationStep3SalariedForm(AccessibleErrorMixin, forms.Form):
    """Step 3 variant: Salaried employee."""
    employer = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={"class": "kc-input w-full", "placeholder": "Employer name"}),
    )
    employment_type = forms.ChoiceField(
        choices=[
            ("", "Employment type"),
            ("permanent", "Permanent"),
            ("contract", "Contract"),
            ("casual", "Casual"),
            ("tsc", "TSC"),
            ("civil_service", "Civil Service"),
        ],
        widget=forms.Select(attrs={"class": "kc-select w-full"}),
    )
    job_title = forms.CharField(
        max_length=200, required=False,
        widget=forms.TextInput(attrs={"class": "kc-input w-full", "placeholder": "Job title"}),
    )
    monthly_income = forms.DecimalField(
        max_digits=14, decimal_places=2, required=False,
        widget=forms.NumberInput(attrs={"class": "kc-input w-full", "placeholder": "Monthly net income (KES)"}),
    )
    employment_duration = forms.CharField(
        max_length=100, required=False,
        widget=forms.TextInput(attrs={"class": "kc-input w-full", "placeholder": "e.g. 3 years"}),
    )


class ApplicationStep3BusinessForm(AccessibleErrorMixin, forms.Form):
    """Step 3 variant: Business owner."""
    business_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={"class": "kc-input w-full", "placeholder": "Business name"}),
    )
    business_type = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"class": "kc-input w-full", "placeholder": "Type of business"}),
    )
    business_location = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={"class": "kc-input w-full", "placeholder": "Business location"}),
    )
    years_in_operation = forms.CharField(
        max_length=50, required=False,
        widget=forms.TextInput(attrs={"class": "kc-input w-full", "placeholder": "e.g. 2 years"}),
    )
    estimated_revenue = forms.DecimalField(
        max_digits=14, decimal_places=2, required=False,
        widget=forms.NumberInput(attrs={"class": "kc-input w-full", "placeholder": "Estimated monthly revenue (KES)"}),
    )


class ApplicationStep5ConsentForm(AccessibleErrorMixin, forms.Form):
    """Step 5: Consent and declaration."""
    privacy_acknowledged = forms.BooleanField(
        label="I have read and understood the Privacy Notice.",
        widget=forms.CheckboxInput(attrs={"class": "checkbox"}),
    )
    contact_consent = forms.BooleanField(
        label="I consent to being contacted by Kitale Capital regarding this application.",
        widget=forms.CheckboxInput(attrs={"class": "checkbox"}),
    )
    accuracy_declaration = forms.BooleanField(
        label="I declare that the information I have provided is accurate and complete.",
        widget=forms.CheckboxInput(attrs={"class": "checkbox"}),
    )
    marketing_consent = forms.BooleanField(
        required=False,
        label="I would like to receive information about products and services from Kitale Capital. (Optional)",
        widget=forms.CheckboxInput(attrs={"class": "checkbox"}),
    )


# ── Administration-side forms ──────────────────────────────────────────────────

ALLOWED_DOC_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}
MAX_DOC_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB


class DocumentUploadForm(forms.Form):
    """Staff-side upload of an application document into private storage."""

    document_type = forms.ChoiceField(
        choices=[
            ("National ID", "National ID"),
            ("Payslip", "Payslip"),
            ("Bank Statement", "Bank Statement"),
            ("M-Pesa Statement", "M-Pesa Statement"),
            ("Business Registration", "Business Registration"),
            ("Logbook", "Vehicle Logbook"),
            ("Property Document", "Property Document"),
            ("Other", "Other"),
        ],
        widget=forms.Select(attrs={"class": "select select-bordered select-sm w-full"}),
    )
    file = forms.FileField(widget=forms.ClearableFileInput(attrs={"class": "file-input file-input-bordered file-input-sm w-full"}))

    def clean_file(self):
        upload = self.cleaned_data.get("file")
        if upload is None:
            raise forms.ValidationError("A file is required.")
        import os
        from django.core.files.base import ContentFile
        ext = os.path.splitext(upload.name)[1].lower()
        if ext not in ALLOWED_DOC_EXTENSIONS:
            raise forms.ValidationError(
                f"Unsupported file type '{ext}'. Allowed: PDF, JPG, PNG."
            )
        if upload.size and upload.size > MAX_DOC_UPLOAD_BYTES:
            raise forms.ValidationError("File exceeds the 5 MB upload limit.")
        # Content sniff: extensions alone are not trusted
        head = upload.read(8)
        upload.seek(0)
        magic = {
            b"%PDF": ".pdf",
            b"\xff\xd8\xff": ".jpg",
            b"\x89PNG": ".png",
        }
        matched = any(head.startswith(sig) for sig in magic)
        if not matched and ext in ALLOWED_DOC_EXTENSIONS:
            raise forms.ValidationError("File content does not match its extension.")
        return upload


class FollowUpForm(forms.Form):
    """Recorded follow-up interaction on an application."""

    OUTCOME_CHOICES = [
        ("reached", "Customer Reached"),
        ("no_answer", "No Answer"),
        ("wrong_number", "Wrong Number"),
        ("callback_requested", "Callback Requested"),
        ("more_info", "Customer Requested More Information"),
        ("docs_submitted", "Customer Submitted Documents"),
        ("not_interested", "Customer Not Interested"),
        ("withdrawn", "Customer Withdrew"),
    ]
    METHOD_CHOICES = [
        ("phone", "Phone Call"),
        ("sms", "SMS"),
        ("email", "Email"),
        ("whatsapp", "WhatsApp"),
        ("branch_visit", "Branch Visit"),
    ]

    contact_method = forms.ChoiceField(
        choices=METHOD_CHOICES,
        widget=forms.Select(attrs={"class": "select select-bordered select-sm w-full"}),
    )
    outcome = forms.ChoiceField(
        choices=OUTCOME_CHOICES,
        widget=forms.Select(attrs={"class": "select select-bordered select-sm w-full"}),
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"class": "textarea textarea-bordered w-full text-sm", "rows": 2}),
    )
    next_follow_up_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date", "class": "input input-bordered input-sm w-full"}),
    )

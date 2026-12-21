"""products/forms.py — product management forms for the administration dashboard."""

from decimal import Decimal
from django import forms

from .models import Product, ProductCategory, ProductFee, ProductRequirement


class ProductForm(forms.ModelForm):
    """Editable product fields. Status changes go through the workflow actions."""

    class Meta:
        model = Product
        fields = [
            "name", "code", "category", "target_customer",
            "short_description", "description",
            "eligibility", "requirements", "benefits", "application_process",
            "minimum_amount", "maximum_amount",
            "minimum_term", "maximum_term", "term_unit",
            "interest_type", "interest_rate", "calculator_enabled",
            "featured_image", "icon", "is_featured", "display_order",
            "meta_title", "meta_description",
        ]
        widgets = {
            "short_description": forms.Textarea(attrs={"rows": 2, "class": "textarea textarea-bordered w-full"}),
            "description": forms.Textarea(attrs={"rows": 5, "class": "textarea textarea-bordered w-full"}),
            "eligibility": forms.Textarea(attrs={"rows": 4, "class": "textarea textarea-bordered w-full"}),
            "requirements": forms.Textarea(attrs={"rows": 4, "class": "textarea textarea-bordered w-full"}),
            "benefits": forms.Textarea(attrs={"rows": 4, "class": "textarea textarea-bordered w-full"}),
            "application_process": forms.Textarea(attrs={"rows": 4, "class": "textarea textarea-bordered w-full"}),
            "meta_description": forms.Textarea(attrs={"rows": 2, "class": "textarea textarea-bordered w-full"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            css = "input input-bordered w-full input-sm"
            if isinstance(field.widget, forms.Textarea):
                css = field.widget.attrs.get("class", "textarea textarea-bordered w-full")
            elif isinstance(field.widget, forms.Select):
                css = "select select-bordered w-full select-sm"
            elif isinstance(field.widget, forms.CheckboxInput):
                css = "checkbox checkbox-sm"
            field.widget.attrs.setdefault("class", css)

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("minimum_amount") and cleaned.get("maximum_amount"):
            if cleaned["minimum_amount"] > cleaned["maximum_amount"]:
                self.add_error("maximum_amount", "Maximum amount must exceed the minimum.")
        if cleaned.get("minimum_term") and cleaned.get("maximum_term"):
            if cleaned["minimum_term"] > cleaned["maximum_term"]:
                self.add_error("maximum_term", "Maximum term must exceed the minimum.")
        if (
            cleaned.get("calculator_enabled")
            and cleaned.get("term_unit") != Product.TermUnit.MONTHS
        ):
            self.add_error(
                "calculator_enabled",
                "Online repayment estimates currently support monthly terms only.",
            )
        rate = cleaned.get("interest_rate")
        if rate is not None and rate < Decimal("0"):
            self.add_error("interest_rate", "Interest rate cannot be negative.")
        return cleaned


class ProductFeeForm(forms.ModelForm):
    class Meta:
        model = ProductFee
        fields = ["name", "fee_type", "amount", "is_upfront", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "input input-bordered input-sm w-full"}),
            "fee_type": forms.Select(attrs={"class": "select select-bordered select-sm w-full"}),
            "amount": forms.NumberInput(attrs={"class": "input input-bordered input-sm w-full", "step": "0.01"}),
            "is_active": forms.CheckboxInput(attrs={"class": "checkbox checkbox-sm"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["is_upfront"].widget.attrs["class"] = "checkbox checkbox-sm"

    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if amount < Decimal("0"):
            raise forms.ValidationError("Fee amount cannot be negative.")
        return amount


class ProductRequirementForm(forms.ModelForm):
    class Meta:
        model = ProductRequirement
        fields = ["requirement_type", "description", "is_mandatory", "display_order"]
        widgets = {
            "requirement_type": forms.Select(attrs={"class": "select select-bordered select-sm w-full"}),
            "description": forms.TextInput(attrs={"class": "input input-bordered input-sm w-full"}),
            "display_order": forms.NumberInput(attrs={"class": "input input-bordered input-sm w-full", "min": 0}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["is_mandatory"].widget.attrs["class"] = "checkbox checkbox-sm"


class CategoryForm(forms.ModelForm):
    class Meta:
        model = ProductCategory
        fields = ["name", "slug", "description", "icon", "display_order", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "slug": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "description": forms.Textarea(attrs={"class": "textarea textarea-bordered w-full", "rows": 3}),
            "icon": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "display_order": forms.NumberInput(attrs={"class": "input input-bordered w-full", "min": 0}),
            "is_active": forms.CheckboxInput(attrs={"class": "checkbox"}),
        }

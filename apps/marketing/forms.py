from urllib.parse import urlsplit

from django import forms

from apps.products.models import Product

from .models import Campaign


class CampaignForm(forms.ModelForm):
    start_at = forms.DateTimeField(
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local", "class": "input input-bordered w-full"},
            format="%Y-%m-%dT%H:%M",
        ),
    )
    end_at = forms.DateTimeField(
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local", "class": "input input-bordered w-full"},
            format="%Y-%m-%dT%H:%M",
        ),
    )

    class Meta:
        model = Campaign
        fields = (
            "name",
            "description",
            "product",
            "image",
            "promotional_copy",
            "start_at",
            "end_at",
            "landing_page",
            "cta_label",
            "target_audience",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "promotional_copy": forms.Textarea(attrs={"rows": 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = Product.objects.filter(
            status=Product.Status.PUBLISHED
        ).order_by("name")
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "input input-bordered w-full")
        for name in ("description", "promotional_copy"):
            self.fields[name].widget.attrs["class"] = "textarea textarea-bordered w-full"

    def clean(self):
        cleaned_data = super().clean()
        start_at = cleaned_data.get("start_at")
        end_at = cleaned_data.get("end_at")
        if start_at and end_at and end_at <= start_at:
            self.add_error("end_at", "The end date must be after the start date.")
        return cleaned_data

    def clean_landing_page(self):
        value = self.cleaned_data["landing_page"].strip()
        if value.startswith("/") and not value.startswith("//") and "\\" not in value:
            return value
        parts = urlsplit(value)
        if parts.scheme not in {"https", "http"} or not parts.netloc:
            raise forms.ValidationError("Enter a safe site path or an http(s) URL.")
        return value

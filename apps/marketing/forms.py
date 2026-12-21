from urllib.parse import urlsplit

from django import forms

from apps.products.models import Product

from .models import Banner, Campaign, Testimonial


def _clean_site_or_http_url(value):
    value = value.strip()
    if not value:
        return value
    if value.startswith("/") and not value.startswith("//") and "\\" not in value:
        return value
    parts = urlsplit(value)
    if parts.scheme not in {"https", "http"} or not parts.netloc or parts.username:
        raise forms.ValidationError("Enter a safe site path or an http(s) URL.")
    return value


class BannerForm(forms.ModelForm):
    start_date = forms.DateTimeField(
        required=False,
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local", "class": "input input-bordered w-full"},
            format="%Y-%m-%dT%H:%M",
        ),
    )
    end_date = forms.DateTimeField(
        required=False,
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local", "class": "input input-bordered w-full"},
            format="%Y-%m-%dT%H:%M",
        ),
    )

    class Meta:
        model = Banner
        fields = [
            "name",
            "heading",
            "subheading",
            "desktop_image",
            "mobile_image",
            "cta_label",
            "cta_url",
            "display_order",
            "start_date",
            "end_date",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "heading": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "subheading": forms.Textarea(attrs={"class": "textarea textarea-bordered w-full", "rows": 3}),
            "desktop_image": forms.ClearableFileInput(attrs={"class": "file-input file-input-bordered w-full"}),
            "mobile_image": forms.ClearableFileInput(attrs={"class": "file-input file-input-bordered w-full"}),
            "cta_label": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "cta_url": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "display_order": forms.NumberInput(attrs={"class": "input input-bordered w-full", "min": 0}),
        }

    def clean_cta_url(self):
        return _clean_site_or_http_url(self.cleaned_data["cta_url"])

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")
        if start_date and end_date and end_date <= start_date:
            self.add_error("end_date", "The end date must be after the start date.")
        return cleaned_data


class TestimonialForm(forms.ModelForm):
    class Meta:
        model = Testimonial
        fields = ["name", "title", "content", "photo", "product", "display_order"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "title": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "content": forms.Textarea(attrs={"class": "textarea textarea-bordered w-full", "rows": 5}),
            "photo": forms.ClearableFileInput(attrs={"class": "file-input file-input-bordered w-full"}),
            "product": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "display_order": forms.NumberInput(attrs={"class": "input input-bordered w-full", "min": 0}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = self.fields["product"].queryset.order_by("name")
        self.fields["product"].required = False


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

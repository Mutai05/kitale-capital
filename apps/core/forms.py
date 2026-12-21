from urllib.parse import urlsplit

from django import forms

from .models import NavigationItem


class AccessibleErrorMixin:
    """Expose bound field validation errors to assistive technology."""

    def full_clean(self):
        super().full_clean()
        if self._errors is None:
            return

        for field_name, errors in self._errors.items():
            field = self.fields.get(field_name)
            if field is None or not errors:
                continue
            bound_field = self[field_name]
            field.widget.attrs["aria-invalid"] = "true"
            field.widget.attrs["aria-describedby"] = f"{bound_field.id_for_label}-error"


class NavigationItemForm(forms.ModelForm):
    class Meta:
        model = NavigationItem
        fields = [
            "label",
            "url",
            "parent",
            "css_class",
            "display_order",
            "desktop_visible",
            "mobile_visible",
            "open_in_new_tab",
        ]
        widgets = {
            "label": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "url": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "parent": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "css_class": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "display_order": forms.NumberInput(attrs={"class": "input input-bordered w-full", "min": 0}),
            "desktop_visible": forms.CheckboxInput(attrs={"class": "checkbox"}),
            "mobile_visible": forms.CheckboxInput(attrs={"class": "checkbox"}),
            "open_in_new_tab": forms.CheckboxInput(attrs={"class": "checkbox"}),
        }

    def __init__(self, *args, menu, **kwargs):
        super().__init__(*args, **kwargs)
        parent_items = NavigationItem.objects.filter(
            menu=menu,
            parent__isnull=True,
        ).order_by("display_order", "label")
        if self.instance.pk:
            parent_items = parent_items.exclude(pk=self.instance.pk)
        self.fields["parent"].queryset = parent_items
        self.fields["parent"].required = False

    def clean_url(self):
        value = self.cleaned_data["url"].strip()
        if not value:
            return value
        if value.startswith("/") and not value.startswith("//") and "\\" not in value:
            return value
        parts = urlsplit(value)
        if parts.scheme not in {"http", "https"} or not parts.netloc or parts.username:
            raise forms.ValidationError("Enter a safe site path or an http(s) URL.")
        return value

    def clean_parent(self):
        parent = self.cleaned_data.get("parent")
        if (
            parent
            and self.instance.pk
            and self.instance.parent_id is None
            and self.instance.children.exists()
        ):
            raise forms.ValidationError(
                "Move or remove this item's children before nesting it."
            )
        return parent

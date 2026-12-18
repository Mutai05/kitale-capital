"""branches/forms.py"""

from django import forms
from .models import Branch, BranchOperatingHour


class BranchForm(forms.ModelForm):
    class Meta:
        model = Branch
        fields = [
            "name", "code", "county", "town",
            "physical_address", "postal_address",
            "telephone", "email",
            "latitude", "longitude",
            "featured_image", "description",
            "is_active", "is_featured", "display_order",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.Textarea):
                field.widget.attrs.setdefault("class", "textarea textarea-bordered w-full")
                field.widget.attrs.setdefault("rows", 3)
            elif isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault("class", "checkbox checkbox-sm")
            elif not isinstance(field.widget, forms.FileInput):
                field.widget.attrs.setdefault("class", "input input-bordered input-sm w-full")

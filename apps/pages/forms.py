from django import forms

from .models import Page


class PageForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields.pop("slug")

    class Meta:
        model = Page
        fields = (
            "title",
            "slug",
            "introduction",
            "content",
            "featured_image",
            "meta_title",
            "meta_description",
        )
        widgets = {
            "title": forms.TextInput(attrs={"class": "kc-input w-full"}),
            "slug": forms.TextInput(attrs={"class": "kc-input w-full"}),
            "introduction": forms.Textarea(attrs={"class": "kc-textarea w-full", "rows": 3}),
            "content": forms.Textarea(attrs={"class": "kc-textarea w-full", "rows": 12}),
            "featured_image": forms.ClearableFileInput(attrs={"class": "file-input file-input-bordered w-full"}),
            "meta_title": forms.TextInput(attrs={"class": "kc-input w-full"}),
            "meta_description": forms.Textarea(attrs={"class": "kc-textarea w-full", "rows": 3}),
        }

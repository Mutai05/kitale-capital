from django import forms

from .models import Article


class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = (
            "title",
            "category",
            "summary",
            "content",
            "featured_image",
            "meta_title",
            "meta_description",
        )
        widgets = {
            "title": forms.TextInput(attrs={"class": "kc-input w-full"}),
            "category": forms.Select(attrs={"class": "kc-select w-full"}),
            "summary": forms.Textarea(attrs={"class": "kc-textarea w-full", "rows": 3}),
            "content": forms.Textarea(attrs={"class": "kc-textarea w-full leading-7", "rows": 22}),
            "featured_image": forms.ClearableFileInput(attrs={
                "class": "file-input file-input-bordered w-full rounded-md border-slate-300 bg-white",
                "accept": "image/*",
            }),
            "meta_title": forms.TextInput(attrs={"class": "kc-input w-full", "maxlength": 200}),
            "meta_description": forms.Textarea(attrs={"class": "kc-textarea w-full", "rows": 4}),
        }

from django import forms
from django.db.models import Q

from apps.products.models import Product

from .models import FAQ, FAQCategory


class FAQForm(forms.ModelForm):
    class Meta:
        model = FAQ
        fields = [
            "question",
            "answer",
            "category",
            "related_product",
            "display_order",
        ]
        widgets = {
            "question": forms.TextInput(attrs={"class": "input input-bordered w-full"}),
            "answer": forms.Textarea(attrs={"class": "textarea textarea-bordered w-full", "rows": 5}),
            "category": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "related_product": forms.Select(attrs={"class": "select select-bordered w-full"}),
            "display_order": forms.NumberInput(attrs={"class": "input input-bordered w-full", "min": 0}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        categories = FAQCategory.objects.filter(is_active=True)
        if self.instance.pk:
            categories = FAQCategory.objects.filter(
                Q(is_active=True) | Q(pk=self.instance.category_id)
            )
        self.fields["category"].queryset = categories.order_by("display_order", "name")
        self.fields["related_product"].queryset = Product.objects.order_by("name")
        self.fields["related_product"].required = False

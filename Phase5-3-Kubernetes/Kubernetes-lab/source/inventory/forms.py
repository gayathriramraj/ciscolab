from django import forms
from .models import Product

class ProductForm(forms.ModelForm):
    quantity = forms.IntegerField(min_value=0, max_value=1000000)

    class Meta:
        model = Product
        fields = ["name", "quantity"]

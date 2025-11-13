from django import forms
from .models import Product, Review

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'image', 'price', 'discount', 'inventory', 'category', 'status']


class ReplyForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['reply_text']
        widgets = {
            'reply_text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
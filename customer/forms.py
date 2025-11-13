from django import forms
from .models import Address
from seller.models import Review

class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = ['address', 'city', 'state', 'postal_code', 'country', 'phone']

class PaymentForm(forms.Form):
    card_number = forms.CharField(max_length=16, min_length=16, label="Card Number")
    expiry_date = forms.CharField(max_length=5, label="Expiry Date (MM/YY)")
    cvv = forms.CharField(max_length=3, min_length=3, label="CVV")
    cardholder_name = forms.CharField(max_length=100, label="Cardholder Name")


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'review_text']
        widgets = {
            'rating': forms.NumberInput(attrs={'min': 1, 'max': 5}),
            'review_text': forms.Textarea(attrs={'rows': 3}),
        }
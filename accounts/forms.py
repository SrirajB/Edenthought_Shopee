from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class SellerRegistrationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in self.fields:
            self.fields[field_name].help_text = None  

class CustomerRegistrationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'password1', 'password2']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in self.fields:
            self.fields[field_name].help_text = None  

    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = 'customer'
        user.is_approved = True  # Automatically approve customers
        if commit:
            user.save()
        return user

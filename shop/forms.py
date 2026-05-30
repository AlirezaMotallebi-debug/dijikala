from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import CustomerProfile, SellerProfile, Store, Product


class SignupForm(UserCreationForm):
    email = forms.EmailField(required=False)
    ROLE_CHOICES = [('customer', 'Customer'), ('seller', 'Seller')]
    role = forms.ChoiceField(choices=ROLE_CHOICES)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'role']


class CustomerProfileForm(forms.ModelForm):
    class Meta:
        model = CustomerProfile
        fields = ['phone']


class StoreForm(forms.ModelForm):
    class Meta:
        model = Store
        fields = ['name', 'description']


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'price', 'description', 'image', 'category', 'stock']


class AddBalanceForm(forms.Form):
    amount = forms.DecimalField(max_digits=10, decimal_places=2, min_value=1000)
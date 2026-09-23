from django import forms
from django.core.validators import validate_email

from opticzone_backend.mongo_db import users


class SignUpForm(forms.Form):
    username = forms.CharField(max_length=150, min_length=3, required=True)
    full_name = forms.CharField(max_length=150, required=True, label="Full Name")
    email = forms.EmailField(required=True, label="Email Address")
    phone = forms.CharField(max_length=20, required=True, label="Phone Number")
    address = forms.CharField(required=True, label="Address", widget=forms.Textarea(attrs={"rows": 3}))
    password1 = forms.CharField(min_length=8, required=True, label="Password", widget=forms.PasswordInput)
    password2 = forms.CharField(min_length=8, required=True, label="Confirm Password", widget=forms.PasswordInput)

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if users.find_one({"username": {"$regex": f"^{__import__('re').escape(username)}$", "$options": "i"}}):
            raise forms.ValidationError("This username is already registered.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        validate_email(email)
        if users.find_one({"email": email}):
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("password1") and cleaned.get("password2") and cleaned["password1"] != cleaned["password2"]:
            self.add_error("password2", "Passwords do not match.")
        return cleaned

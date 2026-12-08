from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Complaint, StatusUpdate


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")


class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ("description", "image", "address", "latitude", "longitude")
        widgets = {
            "description": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": "Describe the problem in English or Hindi. Include how long it has been there.",
            }),
            "address": forms.TextInput(attrs={"placeholder": "Landmark or street (optional)"}),
            "latitude": forms.HiddenInput(),
            "longitude": forms.HiddenInput(),
        }


class StatusUpdateForm(forms.ModelForm):
    class Meta:
        model = StatusUpdate
        fields = ("status", "remark", "after_photo")
        widgets = {"remark": forms.Textarea(attrs={"rows": 2, "placeholder": "What was done?"})}
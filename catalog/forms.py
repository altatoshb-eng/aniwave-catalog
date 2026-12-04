from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Review


class ReviewForm(forms.ModelForm):
    score = forms.TypedChoiceField(choices=[(n, f"{n} / 10") for n in range(1, 11)], coerce=int, widget=forms.Select(attrs={"class": "form-control"}))

    class Meta:
        model = Review
        fields = ["score", "text"]
        widgets = {
            "text": forms.Textarea(attrs={"class": "form-control", "rows": 4, "placeholder": "Поделитесь впечатлением об аниме..."}),
        }


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "E-mail (необязательно)"}))

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.update({"class": "form-control"})

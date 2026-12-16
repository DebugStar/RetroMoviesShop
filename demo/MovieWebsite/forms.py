from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Atsiliepimas, Filmas, Zanras, AsmensVaidmuo, Nuolaida, Uzsakymas, Naudotojas, Klientas


class UserForm(forms.ModelForm):
    """Profilio redagavimas – Naudotojo duomenys."""
    class Meta:
        model = Naudotojas
        fields = ["first_name", "last_name", "email", "phone"]
        labels = {"email": "Email address", "phone": "Phone number"}


class CommentForm(forms.ModelForm):
    class Meta:
        model = Atsiliepimas
        fields = ["rating", "text"]
        widgets = {
            "rating": forms.HiddenInput(),
            "text": forms.Textarea(attrs={
                "rows": 3,
                "class": "form-control",
                "placeholder": "Write a comment..."
            }),
        }


class MovieForm(forms.ModelForm):
    class Meta:
        model = Filmas
        fields = [
            "title", "release_date", "duration", "studio", "resolution",
            "overview", "poster_path", "rating", "genres", "languages", "subtitles",
        ]
        widgets = {
            "release_date": forms.DateInput(attrs={"type": "date"}),
            "overview": forms.Textarea(attrs={"rows": 5}),
            "genres": forms.CheckboxSelectMultiple,
            "languages": forms.CheckboxSelectMultiple,
            "subtitles": forms.CheckboxSelectMultiple,
        }
        labels = {
            "duration": "Duration (min)",
        }
        help_texts = {
            "poster_path": "TMDb poster path, e.g. /abc123.jpg",
        }

    def clean_rating(self):
        rating = self.cleaned_data.get("rating")
        if rating is not None and not (0 <= rating <= 10):
            raise forms.ValidationError("Rating must be between 0 and 10.")
        return rating


class GenreForm(forms.ModelForm):
    class Meta:
        model = Zanras
        fields = ["name"]

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if Zanras.objects.filter(name__iexact=name).exists():
            raise forms.ValidationError("A genre with this name already exists.")
        return name


PersonRoleFormSet = forms.inlineformset_factory(
    Filmas,
    AsmensVaidmuo,
    fields=["person", "role", "character_name"],
    extra=2,
    can_delete=True,
)


# Form for admin to add a discount code
class DiscountForm(forms.ModelForm):
    class Meta:
        model = Nuolaida
        fields = ["code", "percent", "valid_from", "valid_to"]
        widgets = {
            "valid_from": forms.DateInput(attrs={"type": "date"}),
            "valid_to": forms.DateInput(attrs={"type": "date"}),
        }
        labels = {
            "code": "Discount code",
            "percent": "Discount (%)",
            "valid_from": "Valid from",
            "valid_to": "Valid until",
        }

    def clean_code(self):
        code = self.cleaned_data["code"].strip()
        if Nuolaida.objects.filter(code__iexact=code).exists():
            raise forms.ValidationError("This discount code already exists.")
        return code

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("valid_from")
        end = cleaned.get("valid_to")
        if start and end and end < start:
            raise forms.ValidationError("End date cannot be earlier than start date.")
        return cleaned


# Form for client to enter a discount code
class ApplyDiscountForm(forms.Form):
    code = forms.CharField(
        max_length=50,
        label="Discount code",
        widget=forms.TextInput(attrs={"placeholder": "Enter discount code"}),
    )


class OrderEditForm(forms.ModelForm):
    class Meta:
        model = Uzsakymas
        fields = ["is_gift", "gift_email"]
        labels = {
            "is_gift": "This is a gift",
            "gift_email": "Gift recipient's email",
        }

    def clean_gift_email(self):
        is_gift = self.cleaned_data.get("is_gift")
        gift_email = self.cleaned_data.get("gift_email")

        if not is_gift:
            return ""
        if not gift_email:
            raise forms.ValidationError("Enter the gift recipient's email.")
        return gift_email


class RegisterForm(UserCreationForm):
    """Registracija sukuria Klientą (kartu ir Naudotoją)."""
    email = forms.EmailField()

    class Meta:
        model = Klientas
        fields = ("username", "email", "password1", "password2")

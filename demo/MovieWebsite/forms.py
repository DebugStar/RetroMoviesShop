from django import forms
from .models import Profile, Comment, Movie, Genre, PersonRole
from django.contrib.auth.models import User


class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["biography", "favorite_genre"]


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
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
        model = Movie
        fields = [
            "title", "year", "release_date", "duration", "studio", "resolution",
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
        model = Genre
        fields = ["name"]

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if Genre.objects.filter(name__iexact=name).exists():
            raise forms.ValidationError("A genre with this name already exists.")
        return name


PersonRoleFormSet = forms.inlineformset_factory(
    Movie,
    PersonRole,
    fields=["person", "role", "character_name"],
    extra=2,
    can_delete=True,
)

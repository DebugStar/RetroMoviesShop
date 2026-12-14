from django.contrib import admin
from .models import (
    Movie, TvShow, Profile, Comment, Genre, Report,
    Language, Subtitle, Person, PersonRole, Administrator,
    LikedMovie, RecommendedMovie, Cart, Order, Discount,
)


class PersonRoleInline(admin.TabularInline):
    model = PersonRole
    extra = 1
    autocomplete_fields = ["person"]


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ["title", "year", "studio", "resolution", "added_at", "added_by"]
    search_fields = ["title"]
    list_filter = ["resolution", "genres"]
    filter_horizontal = ["genres", "languages", "subtitles"]
    inlines = [PersonRoleInline]


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = ["first_name", "last_name", "birth_date", "gender"]
    search_fields = ["first_name", "last_name"]


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ["name", "tmdb_id", "added_at"]
    search_fields = ["name"]


@admin.register(Administrator)
class AdministratorAdmin(admin.ModelAdmin):
    list_display = ["user", "movies_added_count", "genres_added_count"]


admin.site.register(TvShow)
admin.site.register(Profile)
admin.site.register(Comment)
admin.site.register(Report)
admin.site.register(Language)
admin.site.register(Subtitle)
admin.site.register(PersonRole)
admin.site.register(LikedMovie)
admin.site.register(RecommendedMovie)
admin.site.register(Cart)
admin.site.register(Order)
admin.site.register(Discount)

from . import prenumeratos_admin  # noqa: E402,F401  Prenumeratų posistemė

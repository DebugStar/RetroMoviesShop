from django.contrib import admin, messages
from .models import (
    Filmas, Atsiliepimas, Zanras, Uzklausa,
    Kalba, Subtitrai, Asmuo, AsmensVaidmuo, Administratorius,
    PatinkantisFilmas, Rekomendacija, Krepselis, Uzsakymas, Nuolaida,
    FilmoZanrai, FilmoKalbos, FilmoSubtitrai, Vaidmuo, PaskyrosAktyvumas,
    Naudotojas, Klientas, Moderatorius, prideti_vaidmeni,
)


class PersonRoleInline(admin.TabularInline):
    model = AsmensVaidmuo
    extra = 1
    autocomplete_fields = ["person"]


# Sąryšių lentelės (FilmoZanrai, FilmoKalbos, FilmoSubtitrai)
class FilmoZanraiInline(admin.TabularInline):
    model = FilmoZanrai
    extra = 1


class FilmoKalbosInline(admin.TabularInline):
    model = FilmoKalbos
    extra = 1


class FilmoSubtitraiInline(admin.TabularInline):
    model = FilmoSubtitrai
    extra = 1


@admin.register(Filmas)
class MovieAdmin(admin.ModelAdmin):
    list_display = ["title", "release_date", "studio", "resolution", "added_at", "added_by"]
    search_fields = ["title"]
    list_filter = ["resolution", "genres"]
    inlines = [FilmoZanraiInline, FilmoKalbosInline, FilmoSubtitraiInline, PersonRoleInline]


@admin.register(Asmuo)
class PersonAdmin(admin.ModelAdmin):
    list_display = ["first_name", "last_name", "birth_date", "gender"]
    search_fields = ["first_name", "last_name"]


@admin.register(Zanras)
class GenreAdmin(admin.ModelAdmin):
    list_display = ["name", "tmdb_id", "added_at"]
    search_fields = ["name"]


# --- Naudotojai ---------------------------------------------------------------
NAUDOTOJO_LAUKAI = ["username", "first_name", "last_name", "email", "phone", "date_joined"]


@admin.register(Naudotojas)
class NaudotojasAdmin(admin.ModelAdmin):
    list_display = ["username", "email", "first_name", "last_name", "date_joined"]
    search_fields = ["username", "email"]
    fields = NAUDOTOJO_LAUKAI


@admin.register(Klientas)
class KlientasAdmin(admin.ModelAdmin):
    list_display = ["username", "email", "aktyvumo_busena"]
    search_fields = ["username", "email"]
    fields = NAUDOTOJO_LAUKAI + ["aktyvumo_busena"]
    actions = ["paskirti_moderatoriumi"]

    @admin.action(description="Paskirti moderatoriumi")
    def paskirti_moderatoriumi(self, request, queryset):
        for klientas in queryset:
            prideti_vaidmeni(klientas, Moderatorius, kliento_irasas_id=klientas.pk)
        messages.success(request, f"Moderatoriais paskirta: {queryset.count()}")


@admin.register(Moderatorius)
class ModeratoriusAdmin(admin.ModelAdmin):
    list_display = ["username", "moderavimo_pradzios_data", "ismoderuotu_atsiliepimu_skaicius",
                    "paskutinio_prisijungimo_data"]
    fields = ["moderavimo_pradzios_data", "ismoderuotu_atsiliepimu_skaicius", "paskutinio_prisijungimo_data"]

    def has_add_permission(self, request):
        return False  # moderatorius skiriamas iš Klientų sąrašo (veiksmas „Paskirti moderatoriumi“)


@admin.register(Administratorius)
class AdministratorAdmin(admin.ModelAdmin):
    list_display = ["username", "movies_added_count", "genres_added_count"]
    fields = ["movies_added_count", "genres_added_count"]

    def has_add_permission(self, request):
        return False  # kuriamas komanda createsuperuser


admin.site.register(Atsiliepimas)
admin.site.register(Uzklausa)
admin.site.register(Kalba)
admin.site.register(Subtitrai)
admin.site.register(AsmensVaidmuo)
admin.site.register(PatinkantisFilmas)
admin.site.register(Rekomendacija)
admin.site.register(Krepselis)
admin.site.register(Uzsakymas)
admin.site.register(Nuolaida)
admin.site.register(Vaidmuo)
admin.site.register(PaskyrosAktyvumas)

from . import prenumeratos_admin  # noqa: E402,F401  Prenumeratų posistemė

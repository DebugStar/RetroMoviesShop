"""Prenumeratų posistemės modeliai Django administravimo puslapyje (/admin/)."""
from django.contrib import admin

from .modeliai import Mokejimas, Prenumerata, PrenumeratosPlanas, Raiska


@admin.register(PrenumeratosPlanas)
class PrenumeratosPlanasAdmin(admin.ModelAdmin):
    list_display = ["pavadinimas", "kaina", "trukme_dienomis", "maksimali_raiska", "administratorius"]


@admin.register(Prenumerata)
class PrenumerataAdmin(admin.ModelAdmin):
    list_display = ["klientas", "planas", "pradzios_data", "pabaigos_data", "uzsakymo_data", "mokejimas"]
    list_filter = ["planas"]


@admin.register(Mokejimas)
class MokejimasAdmin(admin.ModelAdmin):
    list_display = ["transakcijos_numeris", "klientas", "suma", "valiuta", "busena", "data", "uzsakymas"]
    list_filter = ["busena"]


admin.site.register(Raiska)

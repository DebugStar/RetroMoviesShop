"""Klientas (lentelė klientas)."""
from django.db import models

from .naudotojas import Naudotojas
from .paskyros_aktyvumas import PaskyrosAktyvumas


class Klientas(Naudotojas):
    """Klientas (lentelė klientas)."""
    user = models.OneToOneField(Naudotojas, on_delete=models.CASCADE, parent_link=True, primary_key=True,
                                related_name="klientas", db_column="id_naudotojas")
    aktyvumo_busena = models.ForeignKey("MovieWebsite.PaskyrosAktyvumas", on_delete=models.PROTECT, null=True, blank=True,
                                        default=PaskyrosAktyvumas.AKTYVI, db_column="aktyvumo_busena")

    class Meta:
        db_table = "klientas"
        verbose_name_plural = "Klientai"

    @property
    def is_active(self):
        return self.aktyvumo_busena_id != PaskyrosAktyvumas.UZBLOKUOTA

    @property
    def klientas_obj(self):
        return self

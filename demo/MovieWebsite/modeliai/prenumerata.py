"""Prenumerata (DB lentelė Prenumerata)."""
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.utils import timezone


class Prenumerata(models.Model):
    pradzios_data = models.DateField(db_column="pradziosdata")
    pabaigos_data = models.DateField(db_column="pabaigosdata")
    uzsakymo_data = models.DateField(default=timezone.localdate, db_column="uzsakymodata")
    id = models.AutoField(primary_key=True, db_column="id_prenumerata")
    klientas = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="prenumeratos",
                                 db_column="fk_klientasid_naudotojas")  # asociacija „įsigyja“
    mokejimas = models.OneToOneField("MovieWebsite.Mokejimas", on_delete=models.PROTECT,
                                     related_name="prenumerata",
                                     db_column="fk_mokejimasid_mokejimas")  # asociacija „apmokama“
    planas = models.ForeignKey("MovieWebsite.PrenumeratosPlanas", on_delete=models.PROTECT,
                               related_name="prenumeratos",
                               db_column="fk_prenumeratosplanasid_prenumeratos_planas")  # asociacija „priskirta“

    class Meta:
        db_table = "prenumerata"
        ordering = ["-pabaigos_data"]
        verbose_name_plural = "Prenumeratos"
        constraints = [
            models.CheckConstraint(condition=Q(pabaigos_data__gt=F("pradzios_data")), name="pabaiga_po_pradzios"),
        ]

    def __str__(self):
        return f"{self.klientas} – {self.planas} ({self.pradzios_data}–{self.pabaigos_data})"

    @staticmethod
    def apskaiciuoti_laikotarpi(klientas, planas, siandien=None):
        """Jei klientas turi galiojančią prenumeratą, nauja prasideda jai pasibaigus (pratęsimas),
        kitaip – šiandien. Pabaiga = pradžia + plano trukmė dienomis."""
        siandien = siandien or timezone.localdate()
        paskutine = (Prenumerata.objects.filter(klientas=klientas, pabaigos_data__gt=siandien)
                     .order_by("-pabaigos_data").first())
        pradzia = paskutine.pabaigos_data if paskutine else siandien
        return pradzia, pradzia + timedelta(days=planas.trukme_dienomis)

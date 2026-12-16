"""Mokėjimas (DB lentelė Mokejimas). Čia įrašomi prenumeratų mokėjimai (fk_Uzsakymasid_Uzsakymas = NULL)
ir užsakymų mokėjimai (fk_Uzsakymasid_Uzsakymas = užsakymas). Būsenos: Laukiamas -> Įvykdytas | Nepavykęs | Atšauktas."""
from django.db import models
from django.utils import timezone


class Mokejimas(models.Model):
    LAUKIAMAS = "Laukiamas"
    IVYKDYTAS = "Įvykdytas"
    NEPAVYKES = "Nepavykęs"
    ATSAUKTAS = "Atšauktas"

    data = models.DateField(default=timezone.localdate)
    suma = models.DecimalField(max_digits=10, decimal_places=2)
    valiuta = models.CharField(max_length=255, null=True, blank=True, default="EUR")
    busena = models.CharField(max_length=255, null=True, blank=True, default=LAUKIAMAS)
    transakcijos_numeris = models.CharField(max_length=50)  # PayPal užsakymo ID
    id = models.AutoField(primary_key=True, db_column="id_mokejimas")
    klientas = models.ForeignKey("MovieWebsite.Klientas", on_delete=models.CASCADE, related_name="mokejimai",
                                 db_column="fk_klientasid_naudotojas")
    uzsakymas = models.OneToOneField("MovieWebsite.Uzsakymas", on_delete=models.CASCADE, null=True, blank=True,
                                     related_name="mokejimas", db_column="fk_uzsakymasid_uzsakymas")

    class Meta:
        db_table = "mokejimas"
        verbose_name_plural = "Mokėjimai"

    def __str__(self):
        return f"{self.transakcijos_numeris} – {self.suma} {self.valiuta} ({self.busena})"

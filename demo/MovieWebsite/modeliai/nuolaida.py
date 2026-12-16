"""Nuolaida (lentelė nuolaida)."""
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class Nuolaida(models.Model):
    """Nuolaida"""
    id = models.BigAutoField(primary_key=True, db_column="id_nuolaida")
    code = models.CharField(max_length=50, unique=True, db_column="kodas")
    percent = models.FloatField(validators=[MinValueValidator(1), MaxValueValidator(100)],
                                null=True, db_column="dydis")
    valid_from = models.DateField(db_column="galiojimo_pradzia")
    valid_to = models.DateField(db_column="galiojimo_pabaiga")
    added_at = models.DateField(default=timezone.localdate, db_column="pridejimo_data")
    order = models.OneToOneField("MovieWebsite.Uzsakymas", on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name="discount", db_column="fk_uzsakymasid_uzsakymas")
    created_by = models.ForeignKey("MovieWebsite.Administratorius", on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name="discounts", db_column="fk_administratoriusid_naudotojas")

    class Meta:
        db_table = "nuolaida"

    def __str__(self):
        return f"{self.code} ({self.percent}%)"

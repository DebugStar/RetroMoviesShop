"""Prenumeratos planas (DB lentelė PrenumeratosPlanas)."""
from django.db import models
from django.db.models import Q


class PrenumeratosPlanas(models.Model):
    pavadinimas = models.CharField(max_length=255, null=True)
    kaina = models.DecimalField(max_digits=10, decimal_places=2)
    trukme_dienomis = models.IntegerField(db_column="trukmedienomis")
    maksimali_raiska = models.ForeignKey("MovieWebsite.Raiska", on_delete=models.PROTECT, null=True, blank=True,
                                         db_column="maksimaliraiska")
    id = models.AutoField(primary_key=True, db_column="id_prenumeratos_planas")
    # asociacija „kuria“ – administratorius, sukūręs planą
    administratorius = models.ForeignKey("MovieWebsite.Administratorius", on_delete=models.PROTECT,
                                         related_name="prenumeratos_planai",
                                         db_column="fk_administratoriusid_naudotojas")

    class Meta:
        db_table = "prenumeratosplanas"
        ordering = ["kaina", "trukme_dienomis"]
        verbose_name = "Prenumeratos planas"
        verbose_name_plural = "Prenumeratos planai"
        constraints = [
            models.CheckConstraint(condition=Q(kaina__gt=0), name="kaina_teigiama"),
            models.CheckConstraint(condition=Q(trukme_dienomis__gt=0), name="trukme_teigiama"),
        ]

    def __str__(self):
        return self.pavadinimas or f"Planas #{self.pk}"

"""Moderatorius (lentelė moderatorius)."""
from django.db import models
from django.utils import timezone

from .naudotojas import Naudotojas


class Moderatorius(Naudotojas):
    """Moderatorius (lentelė moderatorius)."""
    user = models.OneToOneField(Naudotojas, on_delete=models.CASCADE, parent_link=True, primary_key=True,
                                related_name="moderatorius", db_column="id_naudotojas")
    kliento_irasas = models.OneToOneField("MovieWebsite.Klientas", on_delete=models.CASCADE, related_name="moderatoriaus_irasas",
                                    db_column="fk_klientasid_naudotojas")
    moderavimo_pradzios_data = models.DateField(default=timezone.localdate, null=True, blank=True)
    ismoderuotu_atsiliepimu_skaicius = models.PositiveIntegerField(default=0, null=True, blank=True)
    paskutinio_prisijungimo_data = models.DateField(null=True, blank=True)

    class Meta:
        db_table = "moderatorius"
        verbose_name_plural = "Moderatoriai"

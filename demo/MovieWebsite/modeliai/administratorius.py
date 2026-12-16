"""Administratorius (lentelė administratorius)."""
from django.db import models

from .naudotojas import Naudotojas


class Administratorius(Naudotojas):
    """Administratorius (lentelė administratorius)."""
    user = models.OneToOneField(Naudotojas, on_delete=models.CASCADE, parent_link=True, primary_key=True,
                                related_name="administratorius", db_column="id_naudotojas")
    movies_added_count = models.PositiveIntegerField(default=0, db_column="pridetu_filmu_skaicius")
    genres_added_count = models.PositiveIntegerField(default=0, db_column="pridetu_zanru_skaicius")

    class Meta:
        db_table = "administratorius"
        verbose_name = "Administratorius"
        verbose_name_plural = "Administratoriai"

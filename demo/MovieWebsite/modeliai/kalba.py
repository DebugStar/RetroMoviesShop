"""Kalba (lentelė kalba)."""
from django.db import models


class Kalba(models.Model):
    """Kalba"""
    id = models.BigAutoField(primary_key=True, db_column="id_kalba")
    name = models.CharField(max_length=255, db_column="pavadinimas")
    type = models.CharField(max_length=255, blank=True, null=True, help_text="e.g. original, dubbed",
                            db_column="tipas")

    class Meta:
        db_table = "kalba"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.type})" if self.type else self.name

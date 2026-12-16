"""Subtitrai (lentelė subtitrai)."""
from django.db import models


class Subtitrai(models.Model):
    """Subtitrai"""
    id = models.BigAutoField(primary_key=True, db_column="id_subtitrai")
    name = models.CharField(max_length=255, db_column="pavadinimas")
    format = models.CharField(max_length=255, blank=True, null=True, help_text="e.g. SRT, VTT",
                              db_column="formatas")

    class Meta:
        db_table = "subtitrai"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.format})" if self.format else self.name

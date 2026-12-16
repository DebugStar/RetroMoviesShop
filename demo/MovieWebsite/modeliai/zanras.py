"""Žanras (lentelė zanras)."""
from django.db import models
from django.utils import timezone


class Zanras(models.Model):
    """Zanras"""
    id = models.BigAutoField(primary_key=True, db_column="id_zanras")
    tmdb_id = models.IntegerField(unique=True, null=True, blank=True)
    name = models.CharField(max_length=255, db_column="pavadinimas")
    added_at = models.DateField(default=timezone.localdate, null=True, blank=True, db_column="pridejimo_data")

    class Meta:
        db_table = "zanras"

    def __str__(self):
        return self.name

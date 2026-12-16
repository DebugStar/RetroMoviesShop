"""Asmuo (lentelė asmuo)."""
from django.db import models


class Asmuo(models.Model):
    """Asmuo"""
    GENDER_CHOICES = [("M", "Male"), ("F", "Female"), ("O", "Other")]

    id = models.BigAutoField(primary_key=True, db_column="id_asmuo")
    first_name = models.CharField(max_length=255, db_column="vardas")
    last_name = models.CharField(max_length=255, db_column="pavarde")
    birth_date = models.DateField(null=True, blank=True, db_column="gimimo_data")
    gender = models.CharField(max_length=255, choices=GENDER_CHOICES, blank=True, null=True, db_column="lytis")

    class Meta:
        db_table = "asmuo"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

"""Asmens vaidmuo filme (lentelė asmensvaidmuo)."""
from django.db import models


class AsmensVaidmuo(models.Model):
    """AsmensVaidmuo"""
    person = models.ForeignKey("MovieWebsite.Asmuo", on_delete=models.CASCADE, related_name="roles",
                               db_column="fk_asmuoid_asmuo")
    movie = models.ForeignKey("MovieWebsite.Filmas", on_delete=models.CASCADE, related_name="roles",
                              db_column="fk_filmasid_filmas")
    role = models.ForeignKey("MovieWebsite.Vaidmuo", on_delete=models.PROTECT, related_name="asmens_vaidmenys",
                             db_column="id_vaidmuo")
    character_name = models.CharField(max_length=255, blank=True, null=True, help_text="For actors",
                                      db_column="pavadinimas")

    class Meta:
        db_table = "asmensvaidmuo"
        ordering = ["role", "person__last_name"]

    def __str__(self):
        return f"{self.person} - {self.role} ({self.movie})"

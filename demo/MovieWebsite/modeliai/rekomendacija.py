"""Rekomendacija (lentelė rekomenduojamifilmai)."""
from django.db import models
from django.utils import timezone


class Rekomendacija(models.Model):
    """RekomenduojamiFilmai"""
    user = models.ForeignKey("MovieWebsite.Klientas", on_delete=models.CASCADE, related_name="recommended_movies",
                             db_column="fk_klientasid_naudotojas")
    movie = models.ForeignKey("MovieWebsite.Filmas", on_delete=models.CASCADE, related_name="recommended_to",
                              db_column="fk_filmasid_filmas")
    generated_at = models.DateField(default=timezone.localdate, db_column="sugeneravimo_data")

    class Meta:
        db_table = "rekomenduojamifilmai"
        constraints = [models.UniqueConstraint(fields=["user", "movie"], name="unique_recommended_movie")]

    def __str__(self):
        return f"{self.movie.title} -> {self.user.username}"

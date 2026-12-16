"""Patinkantis filmas (lentelė patinkantysfilmai)."""
from django.db import models


class PatinkantisFilmas(models.Model):
    """PatinkantysFilmai"""
    user = models.ForeignKey("MovieWebsite.Klientas", on_delete=models.CASCADE, related_name="liked_movies",
                             db_column="fk_klientasid_naudotojas")
    movie = models.ForeignKey("MovieWebsite.Filmas", on_delete=models.CASCADE, related_name="liked_by",
                              db_column="fk_filmasid_filmas")

    class Meta:
        db_table = "patinkantysfilmai"
        constraints = [models.UniqueConstraint(fields=["user", "movie"], name="unique_liked_movie")]

    def __str__(self):
        return f"{self.user.username} likes {self.movie.title}"

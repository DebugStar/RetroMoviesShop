"""Atsiliepimas (lentelė atsiliepimas)."""
from django.db import models


class Atsiliepimas(models.Model):
    """Atsiliepimas"""
    id = models.BigAutoField(primary_key=True, db_column="id_atsiliepimas")
    user = models.ForeignKey("MovieWebsite.Klientas", on_delete=models.CASCADE, related_name="comments",
                             db_column="fk_klientasid_naudotojas")
    movie = models.ForeignKey("MovieWebsite.Filmas", on_delete=models.CASCADE, related_name="comments",
                              db_column="fk_filmasid_filmas")
    text = models.CharField(max_length=255, blank=True, null=True, db_column="komentaras")
    rating = models.PositiveSmallIntegerField(choices=[(i, str(i)) for i in range(1, 11)],
                                              db_column="reitingas")
    created_at = models.DateTimeField(auto_now_add=True, db_column="pridejimo_data")
    updated_at = models.DateTimeField(null=True, blank=True, db_column="redagavimo_data")
    is_hidden = models.BooleanField(default=False, db_column="pasleptas")

    class Meta:
        db_table = "atsiliepimas"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "movie"], name="one_review_per_user_movie"),
        ]

    def __str__(self):
        return f"{self.user.username}: {(self.text or '')[:30]}"

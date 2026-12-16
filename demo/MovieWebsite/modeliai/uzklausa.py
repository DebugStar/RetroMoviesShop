"""Užklausa – pranešimas apie atsiliepimą (lentelė uzklausa)."""
from django.db import models


class Uzklausa(models.Model):
    """Užklausa – kliento pranešimas apie netinkamą atsiliepimą."""
    id = models.BigAutoField(primary_key=True, db_column="id_uzklausa")
    comment = models.ForeignKey("MovieWebsite.Atsiliepimas", on_delete=models.CASCADE, related_name="reports",
                                db_column="fk_atsiliepimasid_atsiliepimas")
    reporter = models.ForeignKey("MovieWebsite.Klientas", on_delete=models.CASCADE, related_name="reports_made",
                                 db_column="fk_klientasid_naudotojas")
    created_at = models.DateTimeField(auto_now_add=True, db_column="pateikimo_data")

    class Meta:
        db_table = "uzklausa"
        ordering = ["-created_at"]
        verbose_name = "Užklausa"
        verbose_name_plural = "Užklausos"
        constraints = [
            models.UniqueConstraint(fields=["comment", "reporter"], name="one_report_per_user_per_comment"),
        ]

    def __str__(self):
        return f"Reported by {self.reporter.username} on comment {self.comment_id}"

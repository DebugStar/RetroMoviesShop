"""Išvardijimas PaskyrosAktyvumas. Reikšmės sukuriamos automatiškai po migrate."""
from django.db import models
from django.db.models.signals import post_migrate


class PaskyrosAktyvumas(models.Model):
    """Išvardijimas PaskyrosAktyvumas."""
    AKTYVI, UZBLOKUOTA = 1, 2
    REIKSMES = [(1, "aktyvi"), (2, "uzblokuota")]

    id = models.IntegerField(primary_key=True, db_column="id_paskyros_aktyvumas")
    name = models.CharField(max_length=10)

    class Meta:
        db_table = "paskyrosaktyvumas"
        ordering = ["id"]
        verbose_name_plural = "Paskyros aktyvumai"

    def __str__(self):
        return self.name


def _sukurti_reiksmes(sender, **kwargs):
    if getattr(sender, "label", None) != "MovieWebsite":
        return
    for pk, name in PaskyrosAktyvumas.REIKSMES:
        PaskyrosAktyvumas.objects.update_or_create(pk=pk, defaults={"name": name})


post_migrate.connect(_sukurti_reiksmes, dispatch_uid="paskyrosaktyvumas_reiksmes")

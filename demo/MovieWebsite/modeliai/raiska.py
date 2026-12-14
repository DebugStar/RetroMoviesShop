"""Išvardijimas Raiška (DB lentelė Raiska). Reikšmės sukuriamos automatiškai po migrate."""
from django.db import models
from django.db.models.signals import post_migrate

REIKSMES = [(1, "720p"), (2, "1080p"), (3, "4K")]


class Raiska(models.Model):
    R720P, R1080P, R4K = 1, 2, 3

    id = models.IntegerField(primary_key=True, db_column="id_raiska")
    name = models.CharField(max_length=5)

    class Meta:
        db_table = "raiska"
        ordering = ["id"]
        verbose_name_plural = "Raiškos"

    def __str__(self):
        return self.name


def _sukurti_reiksmes(sender, **kwargs):
    if getattr(sender, "label", None) != "MovieWebsite":
        return
    for pk, name in REIKSMES:
        Raiska.objects.update_or_create(pk=pk, defaults={"name": name})


post_migrate.connect(_sukurti_reiksmes, dispatch_uid="prenumeratos_raiskos_reiksmes")

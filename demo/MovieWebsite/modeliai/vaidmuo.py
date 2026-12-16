"""Išvardijimas Vaidmuo. Reikšmės sukuriamos automatiškai po migrate."""
from django.db import models
from django.db.models.signals import post_migrate


class Vaidmuo(models.Model):
    """Išvardijimas Vaidmuo."""
    REZISIERIUS, DIREKTORIUS, AKTORIUS, KOMPOZITORIUS = 1, 2, 3, 4
    REIKSMES = [(1, "rezisierius"), (2, "direktorius"), (3, "aktorius"), (4, "kompozitorius")]

    id = models.IntegerField(primary_key=True, db_column="id_vaidmuo")
    name = models.CharField(max_length=13)

    class Meta:
        db_table = "vaidmuo"
        ordering = ["id"]
        verbose_name_plural = "Vaidmenys"

    # Sąsajoje rodomas angliškas pavadinimas (DB saugomos schemos reikšmės).
    RODOMI = {1: "Director", 2: "Producer", 3: "Actor", 4: "Composer"}

    def __str__(self):
        return self.RODOMI.get(self.pk, self.name)


def _sukurti_reiksmes(sender, **kwargs):
    if getattr(sender, "label", None) != "MovieWebsite":
        return
    for pk, name in Vaidmuo.REIKSMES:
        Vaidmuo.objects.update_or_create(pk=pk, defaults={"name": name})


post_migrate.connect(_sukurti_reiksmes, dispatch_uid="vaidmuo_reiksmes")

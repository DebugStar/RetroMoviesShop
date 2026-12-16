"""Filmas (lentelė filmas) ir jo sąryšių lentelės FilmoZanrai, FilmoKalbos, FilmoSubtitrai."""
from django.db import models
from django.utils import timezone


class Filmas(models.Model):
    """Filmas"""
    id = models.BigAutoField(primary_key=True, db_column="id_filmas")
    title = models.CharField(max_length=255, db_column="pavadinimas")
    release_date = models.DateField(null=True, blank=True, db_column="isleidimo_data")
    duration = models.PositiveIntegerField(help_text="Duration in minutes", db_column="trukme",
                                           null=True, blank=True)
    likes_count = models.PositiveIntegerField(default=0, null=True, db_column="patikimu_kiekis")
    studio = models.CharField(max_length=255, blank=True, null=True, db_column="studija")
    # Išvardijimas Raiska (720p, 1080p, 4K)
    resolution = models.ForeignKey("MovieWebsite.Raiska", on_delete=models.PROTECT, null=True, blank=True,
                                   related_name="filmai", db_column="raiska")
    added_at = models.DateField(default=timezone.localdate, db_column="pridejimo_data")
    added_by = models.ForeignKey("MovieWebsite.Administratorius", on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name="movies_added", db_column="fk_administratoriusid_naudotojas")
    # TMDb duomenys (importas)
    tmdb_id = models.IntegerField(unique=True, null=True, blank=True)
    overview = models.TextField(blank=True, null=True, db_column="aprasymas")
    poster_path = models.CharField(max_length=255, blank=True, null=True, db_column="plakatas")
    rating = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True,
                                 db_column="tmdb_reitingas")

    genres = models.ManyToManyField("MovieWebsite.Zanras", blank=True, through="FilmoZanrai")
    languages = models.ManyToManyField("MovieWebsite.Kalba", blank=True, through="FilmoKalbos")
    subtitles = models.ManyToManyField("MovieWebsite.Subtitrai", blank=True, through="FilmoSubtitrai")

    class Meta:
        db_table = "filmas"

    def __str__(self):
        return self.title

    @property
    def year(self):
        """Išleidimo metai (skaičiuojami iš isleidimo_data)."""
        return self.release_date.year if self.release_date else None


class FilmoZanrai(models.Model):
    movie = models.ForeignKey("MovieWebsite.Filmas", on_delete=models.CASCADE, db_column="fk_filmasid_filmas")
    genre = models.ForeignKey("MovieWebsite.Zanras", on_delete=models.CASCADE, db_column="fk_zanrasid_zanras")

    class Meta:
        db_table = "filmozanrai"
        unique_together = [("movie", "genre")]


class FilmoKalbos(models.Model):
    movie = models.ForeignKey("MovieWebsite.Filmas", on_delete=models.CASCADE, db_column="fk_filmasid_filmas")
    language = models.ForeignKey("MovieWebsite.Kalba", on_delete=models.CASCADE, db_column="fk_kalbaid_kalba")

    class Meta:
        db_table = "filmokalbos"
        unique_together = [("movie", "language")]


class FilmoSubtitrai(models.Model):
    movie = models.ForeignKey("MovieWebsite.Filmas", on_delete=models.CASCADE, db_column="fk_filmasid_filmas")
    subtitle = models.ForeignKey("MovieWebsite.Subtitrai", on_delete=models.CASCADE, db_column="fk_subtitraiid_subtitrai")

    class Meta:
        db_table = "filmosubtitrai"
        unique_together = [("movie", "subtitle")]

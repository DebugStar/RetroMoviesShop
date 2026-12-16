from django.core.management.base import BaseCommand

from MovieWebsite.langai.filmu_turinio_posisteme.tmdb_sasaja import TMDbKlaida
from MovieWebsite.valdikliai.duomenu_kontroles_valdiklis import importuoti_filmus


class Command(BaseCommand):
    help = "Import movies from TMDB"

    def handle(self, *args, **options):
        try:
            kiekis = importuoti_filmus()
        except TMDbKlaida as e:
            self.stderr.write(str(e))
            return
        self.stdout.write(self.style.SUCCESS(f"Imported {kiekis} movies from TMDB."))

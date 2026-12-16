from django.core.management.base import BaseCommand

from MovieWebsite.valdikliai.filmu_rekomendaciju_valdiklis import generuoti_rekomendacijas


class Command(BaseCommand):
    help = "Generate recommended movies for each user based on their liked movies"

    def handle(self, *args, **options):
        kiekis = generuoti_rekomendacijas()
        self.stdout.write(self.style.SUCCESS(f"Recommendations generated for {kiekis} user(s)."))

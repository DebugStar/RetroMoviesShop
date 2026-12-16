"""Filmų rekomendacijų valdiklis: rekomendacijos pagal kliento patinkančius filmus.

Kviečiamas Laikmačio sąsajos (kas valandą) ir komandos generate_recommendations.
"""
from django.db.models import Avg, Q
from django.utils import timezone

from ..models import Filmas, Klientas, PatinkantisFilmas, Rekomendacija


def generuoti_rekomendacijas():
    """Kiekvienam klientui sugeneruoja iki 6 rekomenduojamų filmų. Grąžina atnaujintų klientų skaičių."""
    today = timezone.localdate()
    updated_users = 0

    for user in Klientas.objects.all():
        liked_ids = list(
            PatinkantisFilmas.objects.filter(user=user).values_list("movie_id", flat=True)
        )
        if not liked_ids:
            continue

        # Genres of the liked movies
        genre_ids = (
            Filmas.objects.filter(id__in=liked_ids)
            .values_list("genres__id", flat=True)
            .distinct()
        )

        # Top rated movies from those genres (excluding already liked)
        top_movies = (
            Filmas.objects.filter(genres__id__in=genre_ids)
            .exclude(id__in=liked_ids)
            .annotate(avg_rating=Avg("comments__rating", filter=Q(comments__is_hidden=False)))
            .distinct()
            .order_by("-avg_rating", "-rating", "title")[:6]
        )

        # Replace old recommendations with the new list
        Rekomendacija.objects.filter(user=user).delete()
        for movie in top_movies:
            Rekomendacija.objects.create(user=user, movie=movie, generated_at=today)
        updated_users += 1

    return updated_users

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db.models import Avg, Q
from django.utils import timezone
from MovieWebsite.models import Movie, LikedMovie, RecommendedMovie


class Command(BaseCommand):
    help = "Generate recommended movies for each user based on their liked movies"

    def handle(self, *args, **options):
        today = timezone.localdate()
        updated_users = 0

        # Loop through every user
        for user in User.objects.all():
            liked_ids = list(
                LikedMovie.objects.filter(user=user).values_list("movie_id", flat=True)
            )

            # Skip user if liked list is empty
            if not liked_ids:
                continue

            # Find genres from liked movies
            genre_ids = (
                Movie.objects.filter(id__in=liked_ids)
                .values_list("genres__id", flat=True)
                .distinct()
            )

            # Select top rated movies from those genres (excluding already liked)
            top_movies = (
                Movie.objects.filter(genres__id__in=genre_ids)
                .exclude(id__in=liked_ids)
                .annotate(
                    avg_rating=Avg("comments__rating", filter=Q(comments__is_hidden=False))
                )
                .distinct()
                .order_by("-avg_rating", "-rating", "title")[:6]
            )

            # Replace old recommendations with the new list
            RecommendedMovie.objects.filter(user=user).delete()
            for movie in top_movies:
                RecommendedMovie.objects.create(
                    user=user,
                    movie=movie,
                    generated_at=today,
                )
            updated_users += 1

        self.stdout.write(
            self.style.SUCCESS(f"Recommendations generated for {updated_users} user(s).")
        )

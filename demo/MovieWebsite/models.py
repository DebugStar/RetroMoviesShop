from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

# Create your models here.

class Genre(models.Model):
    """Zanras"""
    tmdb_id = models.IntegerField(unique=True, null=True, blank=True)
    name = models.CharField(max_length=50)
    added_at = models.DateField(default=timezone.now)

    def __str__(self):
        return self.name

class Language(models.Model):
    """Kalba"""
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=255, blank=True, help_text="e.g. original, dubbed")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.type})" if self.type else self.name


class Subtitle(models.Model):
    """Subtitrai"""
    name = models.CharField(max_length=255)
    format = models.CharField(max_length=255, blank=True, help_text="e.g. SRT, VTT")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.format})" if self.format else self.name


class Person(models.Model):
    """Asmuo"""
    GENDER_CHOICES = [("M", "Male"), ("F", "Female"), ("O", "Other")]

    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    birth_date = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True)

    class Meta:
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Administrator(models.Model):
    """Administratorius - an admin (Naudotojas) with counters of added movies and genres."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    movies_added_count = models.PositiveIntegerField(default=0)
    genres_added_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.user.username


class Movie(models.Model):
    tmdb_id = models.IntegerField(unique=True, null=True, blank=True)
    title = models.CharField(max_length=200)
    year = models.IntegerField(null=True, blank=True)
    overview = models.TextField(blank=True)
    poster_path = models.CharField(max_length=200, blank=True)
    genres = models.ManyToManyField(Genre, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True)

    RESOLUTION_CHOICES = [("720p", "720p"), ("1080p", "1080p"), ("4K", "4K")]

    release_date = models.DateField(null=True, blank=True)
    duration = models.PositiveIntegerField(null=True, blank=True, help_text="Duration in minutes")
    likes_count = models.PositiveIntegerField(default=0)
    studio = models.CharField(max_length=255, blank=True)
    resolution = models.CharField(max_length=5, choices=RESOLUTION_CHOICES, blank=True)
    added_at = models.DateField(default=timezone.now)
    added_by = models.ForeignKey(
        Administrator,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="movies_added",
    )
    languages = models.ManyToManyField(Language, blank=True)
    subtitles = models.ManyToManyField(Subtitle, blank=True)

    def __str__(self):
        return self.title


class PersonRole(models.Model):
    """AsmensVaidmuo - a person's role in a movie."""
    ROLE_CHOICES = [
        ("director", "Director"),
        ("producer", "Producer"),
        ("actor", "Actor"),
        ("composer", "Composer"),
    ]

    person = models.ForeignKey(Person, on_delete=models.CASCADE, related_name="roles")
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="roles")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    character_name = models.CharField(max_length=255, blank=True, help_text="For actors")

    class Meta:
        ordering = ["role", "person__last_name"]

    def __str__(self):
        return f"{self.person} - {self.get_role_display()} ({self.movie})"

class TvShow(models.Model):
    tmdb_id = models.IntegerField(unique=True, null=True, blank=True)
    title = models.CharField(max_length=200)
    year = models.IntegerField(null=True, blank=True)
    toyear = models.IntegerField(null=True, blank=True)
    overview = models.TextField(blank=True)
    poster_path = models.CharField(max_length=200, blank=True)
    genres = models.ManyToManyField(Genre, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True)


class Comment(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="comments"
    )
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="comments"
    )
    tvshow = models.ForeignKey(
        TvShow,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="comments"
    )
    text = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)
    is_hidden = models.BooleanField(default=False)

    rating = models.PositiveSmallIntegerField(
        choices=[(i, str(i)) for i in range(1, 11)],
        null=False,
        blank=False
    )

    class Meta:
        ordering = ["-created_at"]
        permissions = [
            ("can_delete_comments", "Can delete any comment"),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "movie"],
                name="one_review_per_user_movie"
            ),
            models.UniqueConstraint(
                fields=["user", "tvshow"],
                name="one_review_per_user_tvshow"
            ),
        ]

    def __str__(self):
        return f"{self.user.username}: {self.text[:30]}"


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    biography=models.CharField(max_length=300)
    favorite_genre=models.CharField(max_length=50)

    class Meta:
        permissions = [("can_block_users", "Can block and unblock users")]

class Report(models.Model):
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name="reports")
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reports_made")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["comment", "reporter"], name="one_report_per_user_per_comment"),
        ]

    def __str__(self):
        return f"Reported by {self.reporter.username} on comment {self.comment_id}"


# Liked movies (PatinkantysFilmai)
class LikedMovie(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="liked_movies")
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="liked_by")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "movie"], name="unique_liked_movie"),
        ]

    def __str__(self):
        return f"{self.user.username} likes {self.movie.title}"


# Generated movie recommendations (RekomenduojamiFilmai)
class RecommendedMovie(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="recommended_movies")
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="recommended_to")
    generated_at = models.DateField(default=timezone.now)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "movie"], name="unique_recommended_movie"),
        ]

    def __str__(self):
        return f"{self.movie.title} -> {self.user.username}"


# Shopping cart (Krepselis)
class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="carts")
    movies = models.ManyToManyField(Movie, blank=True, related_name="carts")
    tvshows = models.ManyToManyField(TvShow, blank=True, related_name="carts")
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    quantity = models.PositiveIntegerField(default=0)
    is_ordered = models.BooleanField(default=False)

    def __str__(self):
        return f"Cart #{self.pk} ({self.user.username})"


# Client order (Uzsakymas)
class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    cart = models.OneToOneField(Cart, on_delete=models.CASCADE, related_name="order")
    order_number = models.PositiveIntegerField(unique=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateField(default=timezone.now)
    status = models.CharField(max_length=50, default="Pending")
    email = models.EmailField(blank=True)
    is_gift = models.BooleanField(default=False)
    gift_email = models.EmailField(blank=True)
    paypal_order_id = models.CharField(max_length=50, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Order #{self.order_number} ({self.user.username})"


# Discount code (Nuolaida)
class Discount(models.Model):
    code = models.CharField(max_length=50, unique=True)
    percent = models.FloatField(validators=[MinValueValidator(1), MaxValueValidator(100)])
    valid_from = models.DateField()
    valid_to = models.DateField()
    added_at = models.DateField(default=timezone.now)
    order = models.OneToOneField(
        Order,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="discount",
    )
    created_by = models.ForeignKey(
        Administrator,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="discounts",
    )

    def __str__(self):
        return f"{self.code} ({self.percent}%)"

from .modeliai import Mokejimas, Prenumerata, PrenumeratosPlanas, Raiska  # noqa: E402,F401  Prenumeratų posistemė
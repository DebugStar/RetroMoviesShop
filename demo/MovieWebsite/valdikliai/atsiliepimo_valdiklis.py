"""Atsiliepimo valdiklis: atsiliepimo sukūrimas, redagavimas, ištrynimas, pranešimas apie atsiliepimą
ir filmų reitingų statistika."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from ..forms import (
    CommentForm,
)
from ..models import (
    Atsiliepimas, Filmas, Uzklausa, Zanras,
)
from ._bendra import back_to_item


@login_required
def delete_comment(request, pk):
    comment = get_object_or_404(Atsiliepimas, pk=pk)

    if comment.user != request.user:
        raise PermissionDenied

    if request.method != "POST":
        return render(request, "atsiliepimu_posisteme/atsiliepimo_istrynimo_patvirtinimo_langas.html",
                      {"comment": comment})

    comment.delete()
    messages.success(request, "Comment deleted")
    return back_to_item(comment)



@login_required
@require_POST
def edit_comment(request, pk):
    comment = get_object_or_404(
        Atsiliepimas,
        pk=pk,
        user=request.user
    )

    form = CommentForm(request.POST, instance=comment)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.updated_at = timezone.now()  # Atsiliepimas.redagavimo_data
        comment.save()
        messages.success(request, "Review updated successfully.")
    else:
        messages.error(request, "Could not update review. Check your input.")

    return redirect("movie_detail", pk=comment.movie_id)



@login_required
@require_POST
def report_comment(request, pk):
    comment = get_object_or_404(Atsiliepimas, pk=pk)

    if comment.user == request.user:
        messages.error(request, "You can't report your own comment.")
    else:
        _, created = Uzklausa.objects.get_or_create(comment=comment, reporter=request.user.klientas_obj)
        if created:
            messages.success(request, "Thanks, the comment has been reported")
        else:
            messages.info(request, "You have already reported this comment")

    return back_to_item(comment)



def movie_statistics(request):
    movies = Filmas.objects.all()

    genre = request.GET.get("genre", "")
    year = request.GET.get("year", "")
    min_rating = request.GET.get("min_rating", "")
    min_count = request.GET.get("min_count", "")

    if genre.isdigit():
        movies = movies.filter(genres__id=int(genre))

    if year.isdigit():
        movies = movies.filter(release_date__year=int(year))

    movies = movies.annotate(
        average_rating=Avg(
            "comments__rating",
            filter=Q(comments__is_hidden=False)
        ),
        rating_count=Count(
            "comments",
            filter=Q(
                comments__is_hidden=False,
                comments__rating__isnull=False
            )
        )
    ).filter(rating_count__gt=0)

    try:
        if min_rating:
            movies = movies.filter(
                average_rating__gte=float(min_rating)
            )
    except ValueError:
        pass

    if min_count.isdigit():
        movies = movies.filter(
            rating_count__gte=int(min_count)
        )

    movies = movies.order_by("-average_rating", "title")

    return render(request, "atsiliepimu_posisteme/filmu_reitingu_statistikos_langas.html", {
        "movies": movies,
        "genres": Zanras.objects.order_by("name"),
        "selected_genre": genre,
        "selected_year": year,
        "selected_rating": min_rating,
        "selected_count": min_count,
    })



def sukurti_atsiliepima(request, movie, already_reviewed):
    """PA „Sukurti filmo atsiliepimą“. Grąžina nukreipimą arba formą su klaidomis."""
    if not request.user.is_authenticated:
        return redirect("login")

    if already_reviewed:
        messages.error(
            request,
            "You have already reviewed this movie."
        )
        return redirect("movie_detail", pk=movie.pk)

    form = CommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.user = request.user.klientas_obj
        comment.movie = movie
        comment.save()

        return redirect("movie_detail", pk=movie.pk)
    return form

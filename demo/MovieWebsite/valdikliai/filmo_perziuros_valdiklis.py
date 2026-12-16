"""Filmo peržiūros valdiklis: filmo peržiūros (informacijos) langas."""
from django.shortcuts import get_object_or_404, render

from ..forms import (
    CommentForm,
)
from ..models import (
    Atsiliepimas, Filmas, PatinkantisFilmas,
)
from ._bendra import langas_pagal_vaidmeni
from . import atsiliepimo_valdiklis


def movie_detail(request, pk):
    movie = get_object_or_404(
        Filmas.objects.prefetch_related("genres"),
        pk=pk
    )

    already_reviewed = False
    is_liked = False

    if request.user.is_authenticated:
        already_reviewed = Atsiliepimas.objects.filter(
            user=request.user,
            movie=movie
        ).exists()
        is_liked = PatinkantisFilmas.objects.filter(
            user=request.user,
            movie=movie
        ).exists()

    if request.method == "POST":
        # Atsiliepimo sukūrimas – Atsiliepimo valdiklis
        result = atsiliepimo_valdiklis.sukurti_atsiliepima(request, movie, already_reviewed)
        if not isinstance(result, CommentForm):
            return result
        form = result
    else:
        form = CommentForm()

    comments = movie.comments.select_related("user")

    return render(request, langas_pagal_vaidmeni(request, "filmo_perziuros_langas"), {
        "movie": movie,
        "comments": comments,
        "form": form,
        "already_reviewed": already_reviewed,
        "is_liked": is_liked,
    })


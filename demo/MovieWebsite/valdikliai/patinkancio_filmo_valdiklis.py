"""Patinkančio filmo valdiklis: filmo pažymėjimas patinkančiu."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from ..models import (
    Filmas, PatinkantisFilmas,
)


# Client: mark or unmark a movie as liked
@login_required
@require_POST
def toggle_like_movie(request, pk):
    movie = get_object_or_404(Filmas, pk=pk)
    liked = PatinkantisFilmas.objects.filter(user=request.user, movie=movie).first()

    if liked:
        liked.delete()
        if movie.likes_count > 0:
            movie.likes_count -= 1
            movie.save(update_fields=["likes_count"])
        messages.info(request, f"Removed \"{movie.title}\" from favourites.")
    else:
        PatinkantisFilmas.objects.create(user=request.user.klientas_obj, movie=movie)
        movie.likes_count += 1
        movie.save(update_fields=["likes_count"])
        messages.success(request, f"Added \"{movie.title}\" to favourites!")

    return redirect("movie_detail", pk=movie.pk)


"""Filmo šalinimo valdiklis: filmo pašalinimas (administratorius)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from ..models import (
    Filmas,
)
from ._bendra import staff_required


@login_required
@staff_required
def movie_delete(request, pk):
    movie = get_object_or_404(Filmas, pk=pk)
    if request.method == "POST":
        title = movie.title
        movie.delete()
        messages.success(request, f"Movie \"{title}\" has been deleted.")
        return redirect("movie_manage")
    return render(request, "administratoriu_posisteme/salinimo_patvirtinimo_langas.html", {
        "object_type": "movie",
        "object_name": movie.title,
        "warning": "All comments and cast/crew roles of this movie will be deleted too.",
        "cancel_url": "movie_manage",
    })


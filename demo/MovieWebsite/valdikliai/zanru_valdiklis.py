"""Žanrų valdiklis: žanrų valdymas, pridėjimas ir šalinimas (administratorius)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, F
from django.shortcuts import get_object_or_404, redirect, render

from ..forms import (
    GenreForm,
)
from ..models import (
    Administratorius, Zanras,
)
from ._bendra import staff_required


@login_required
@staff_required
def genre_manage(request):
    genres = Zanras.objects.annotate(
        movie_count=Count("filmas", distinct=True),
    ).order_by("name")
    return render(request, "administratoriu_posisteme/zanru_valdymo_langas.html", {"genres": genres})



@login_required
@staff_required
def genre_delete(request, pk):
    genre = get_object_or_404(Zanras, pk=pk)
    if request.method == "POST":
        name = genre.name
        genre.delete()
        messages.success(request, f"Genre \"{name}\" has been deleted.")
        return redirect("genre_manage")
    used = genre.filmas_set.count()
    return render(request, "administratoriu_posisteme/salinimo_patvirtinimo_langas.html", {
        "object_type": "genre",
        "object_name": genre.name,
        "warning": f"This genre will be removed from {used} movie(s). The movies themselves stay." if used else "",
        "cancel_url": "genre_manage",
    })



@login_required
@staff_required
def genre_add(request):
    if request.method == "POST":
        form = GenreForm(request.POST)
        if form.is_valid():
            admin_profile = Administratorius.objects.get(pk=request.user.pk)
            with transaction.atomic():
                genre = form.save()
                Administratorius.objects.filter(pk=admin_profile.pk).update(
                    genres_added_count=F("genres_added_count") + 1
                )
            messages.success(request, f"Genre \"{genre.name}\" has been added.")
            return redirect("genre_manage")
    else:
        form = GenreForm()
    return render(request, "administratoriu_posisteme/zanro_pridejimo_langas.html", {"form": form})


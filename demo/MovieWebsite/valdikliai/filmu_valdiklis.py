"""Filmų valdiklis: filmų valdymas ir redagavimas (administratorius)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from ..forms import (
    MovieForm, PersonRoleFormSet,
)
from ..models import (
    Filmas,
)
from ._bendra import staff_required


@login_required
@staff_required
def movie_manage(request):
    query = request.GET.get("q", "").strip()
    items = Filmas.objects.prefetch_related("genres").order_by("title")
    if query:
        items = items.filter(title__icontains=query)
    page = Paginator(items, 25).get_page(request.GET.get("page"))
    return render(request, "administratoriu_posisteme/filmu_valdymo_langas.html", {"movies": page, "page_obj": page, "query": query})



@login_required
@staff_required
def movie_edit(request, pk):
    movie = get_object_or_404(Filmas, pk=pk)
    if request.method == "POST":
        form = MovieForm(request.POST, instance=movie)
        formset = PersonRoleFormSet(request.POST, instance=movie)
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                form.save()
                formset.save()
            messages.success(request, f"Movie \"{movie.title}\" has been updated.")
            return redirect("movie_manage")
    else:
        form = MovieForm(instance=movie)
        formset = PersonRoleFormSet(instance=movie)
    return render(request, "administratoriu_posisteme/filmo_redagavimo_langas.html", {"form": form, "formset": formset, "movie": movie})


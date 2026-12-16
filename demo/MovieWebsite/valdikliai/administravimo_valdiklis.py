"""Administravimo valdiklis: administravimo langas ir prenumeratos planai.

Prenumeratos planų dalis (Deimantė Mišeikytė):

PA: peržiūrėti prenumeratos planų sąrašą (administratorius, 3.2 pav.), sukurti planą (2.27, 3.3 pav.),
redaguoti planą (2.28, 3.4 pav.).
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from ..models import Administratorius, Filmas, Zanras
from ..modeliai import PrenumeratosPlanas
from ..prenumeratos_forms import PrenumeratosPlanoForma
from ._bendra import staff_required


PRENUMERATOS_PLANU_SARASO_LANGAS = "administratoriu_posisteme/prenumeratos_planu_saraso_langas.html"
PRENUMERATOS_PLANO_KURIMO_LANGAS = "administratoriu_posisteme/prenumeratos_plano_kurimo_langas.html"
PRENUMERATOS_PLANO_REDAGAVIMO_LANGAS = "administratoriu_posisteme/prenumeratos_plano_redagavimo_langas.html"


@login_required
@staff_required
def prenumeratos_planu_sarasas(request):
    planai = (PrenumeratosPlanas.objects
              .select_related("maksimali_raiska", "administratorius")
              .annotate(prenumeratu_skaicius=Count("prenumeratos")))
    return render(request, PRENUMERATOS_PLANU_SARASO_LANGAS, {"planai": planai})


@login_required
@staff_required
def prenumeratos_plano_kurimas(request):
    if request.method == "POST":
        form = PrenumeratosPlanoForma(request.POST)
        if form.is_valid():
            planas = form.save(commit=False)
            planas.administratorius = Administratorius.objects.get(pk=request.user.pk)
            planas.save()
            messages.success(request, f"Subscription plan \"{planas}\" has been created.")
            return redirect("subscriptions")
        messages.error(request, "Subscription plan data is invalid. Correct the errors and try again.")
    else:
        form = PrenumeratosPlanoForma()
    return render(request, PRENUMERATOS_PLANO_KURIMO_LANGAS, {"form": form})


@login_required
@staff_required
def prenumeratos_plano_redagavimas(request, pk):
    planas = get_object_or_404(PrenumeratosPlanas, pk=pk)
    if request.method == "POST":
        form = PrenumeratosPlanoForma(request.POST, instance=planas)
        if form.is_valid():
            planas = form.save()
            messages.success(request, f"Subscription plan \"{planas}\" has been updated.")
            return redirect("subscriptions")
        messages.error(request, "Subscription plan data is invalid. Correct the errors and try again.")
    else:
        form = PrenumeratosPlanoForma(instance=planas)
    return render(request, PRENUMERATOS_PLANO_REDAGAVIMO_LANGAS, {"form": form, "planas": planas})


@login_required
@staff_required
def admin_panel(request):
    admin_profile = Administratorius.objects.get(pk=request.user.pk)
    context = {
        "admin_profile": admin_profile,
        "movie_count": Filmas.objects.count(),
        "genre_count": Zanras.objects.count(),
    }
    return render(request, "administratoriu_posisteme/administravimo_langas.html", context)


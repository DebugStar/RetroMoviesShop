"""Moderacijos valdiklis: klientų sąrašas, blokavimas, atsiliepimų slėpimas ir pranešimų peržiūra."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ..models import (
    Atsiliepimas, Klientas, Moderatorius, PaskyrosAktyvumas, Uzklausa,
)
from ._bendra import back_to_item, can_moderate


@login_required
@user_passes_test(lambda u: u.is_staff or u.is_moderator)
def userslist(request):
    users = Klientas.objects.select_related("aktyvumo_busena").order_by("username")
    return render(request, "moderatoriaus_posisteme/klientu_saraso_langas.html", {"users": users})



@login_required
@require_POST
def toggle_block_user(request, username):
    if not can_moderate(request.user):
        raise PermissionDenied

    target = get_object_or_404(Klientas, username=username)

    if target == request.user:
        messages.error(request, "You cannot block yourself.")
    elif target.is_staff or target.is_moderator:
        messages.error(request, "You cannot block this user.")
    else:
        # Klientas.aktyvumo_busena: aktyvi <-> uzblokuota
        target.aktyvumo_busena_id = (
            PaskyrosAktyvumas.UZBLOKUOTA if target.is_active else PaskyrosAktyvumas.AKTYVI
        )
        target.save(update_fields=["aktyvumo_busena"])
        state = "unblocked" if target.is_active else "blocked"
        messages.success(request, f"User {target.username} has been {state}.")

    return redirect("profile", username=username)



@login_required
@require_POST
def toggle_hide_comment(request, pk):
    if not can_moderate(request.user):
        raise PermissionDenied

    comment = get_object_or_404(Atsiliepimas, pk=pk)
    comment.is_hidden= not comment.is_hidden
    comment.save(update_fields=["is_hidden"])

    # Moderatorius.ismoderuotu_atsiliepimu_skaicius
    if comment.is_hidden:
        Moderatorius.objects.filter(pk=request.user.pk).update(
            ismoderuotu_atsiliepimu_skaicius=F("ismoderuotu_atsiliepimu_skaicius") + 1
        )

    state = "hidden" if comment.is_hidden else "visible again"
    messages.success(request, f"Comment is now {state}.")
    return back_to_item(comment)



@login_required
def reports_list(request):
    if not can_moderate(request.user):
        raise PermissionDenied

    reports = Uzklausa.objects.select_related(
        "reporter", "comment__user", "comment__movie"
    )
    return render(request, "moderatoriaus_posisteme/atsiliepimu_pranesimu_langas.html", {"reports": reports})


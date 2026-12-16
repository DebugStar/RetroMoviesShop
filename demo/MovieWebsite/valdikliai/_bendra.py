"""Bendros valdiklių pagalbinės funkcijos (ne atskiras architektūros valdiklis)."""
from decimal import Decimal

from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import redirect

MOVIE_PRICE = Decimal("9.99")

staff_required = user_passes_test(lambda u: u.is_active and u.is_staff)

# Langai, kurie architektūroje kartojasi keliose posistemėse. Valdiklis parenka posistemės
# langą pagal vaidmenį: svečias – Filmų turinio, moderatorius – Moderatoriaus, kiti – Naudotojo.
_SVECIO_LANGAI = {"filmo_perziuros_langas": "filmo_informacijos_langas"}


def langas_pagal_vaidmeni(request, langas):
    user = request.user
    if not user.is_authenticated:
        return f"filmu_turinio_posisteme/{_SVECIO_LANGAI.get(langas, langas)}.html"
    if user.is_moderator:
        return f"moderatoriaus_posisteme/{langas}.html"
    return f"naudotojo_posisteme/{langas}.html"


def can_moderate(user):
    return user.is_authenticated and (user.is_staff or user.is_moderator)


def back_to_item(comment):
    return redirect("movie_detail", pk=comment.movie_id)

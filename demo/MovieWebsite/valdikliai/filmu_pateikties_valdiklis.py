"""Filmų pateikties valdiklis: pagrindinis langas ir filmų sąrašas."""
from django.core.paginator import Paginator
from django.shortcuts import render

from ..models import (
    Filmas, Rekomendacija, Zanras,
)
from ._bendra import langas_pagal_vaidmeni
from .paieskos_valdiklis import SORT_OPTIONS, apply_filters, apply_sort, search_movies


def home(request):
    recommended_movies = []
    if request.user.is_authenticated:
        recommended_movies = Rekomendacija.objects.filter(
            user=request.user
        ).select_related("movie")
    return render(request, langas_pagal_vaidmeni(request, "pagrindinis_langas"), {"recommended_movies": recommended_movies})



def movies(request):
    query = request.GET.get("q", "").strip()
    items = Filmas.objects.prefetch_related("genres")
    items, filters = apply_filters(items, request.GET)
    items, keywords = search_movies(items, query)
    items, sort = apply_sort(items, request.GET.get("sort", ""), bool(keywords))

    page = Paginator(items, 24).get_page(request.GET.get("page"))

    params = request.GET.copy()
    params.pop("page", None)

    return render(request, langas_pagal_vaidmeni(request, "filmu_saraso_langas"), {
        "movies": page,
        "page_obj": page,
        "query": query,
        "keywords": keywords,
        "filters": filters,
        "sort": sort,
        "sort_options": SORT_OPTIONS,
        "genres": Zanras.objects.order_by("name"),
        "extra_query": params.urlencode(),
        "is_filtered": bool(keywords) or any(filters.values()),
    })


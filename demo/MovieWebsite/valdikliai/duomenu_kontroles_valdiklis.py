"""Duomenų kontrolės valdiklis: filmų katalogo duomenų importas ir patikra.

Gauna duomenis per TMDb sąsają, juos patikrina ir įrašo į DB (Filmas, Žanras).
"""
from datetime import date

from ..langai.filmu_turinio_posisteme.tmdb_sasaja import TMDbSasaja
from ..models import Filmas, Zanras

PAGES = 5


def data_is_teksto(tekstas):
    try:
        return date.fromisoformat(tekstas) if tekstas else None
    except ValueError:
        return None


def importuoti_filmus(puslapiu=PAGES):
    """Importuoja žanrus ir populiariausius filmus. Grąžina importuotų filmų skaičių."""
    sasaja = TMDbSasaja()

    for g in sasaja.filmu_zanrai():
        Zanras.objects.update_or_create(tmdb_id=g["id"], defaults={"name": g["name"]})

    movies_count = 0
    for page in range(1, puslapiu + 1):
        for m in sasaja.populiarus_filmai(page):
            if not m.get("title"):
                continue  # duomenų patikra: be pavadinimo filmas neįrašomas
            movie, _ = Filmas.objects.update_or_create(
                tmdb_id=m["id"],
                defaults={
                    "title": m["title"][:255],
                    "release_date": data_is_teksto(m.get("release_date", "")),
                    "overview": m.get("overview") or "",
                    "poster_path": m.get("poster_path") or "",
                    "rating": round(m.get("vote_average") or 0, 1),
                },
            )
            movie.genres.set(Zanras.objects.filter(tmdb_id__in=m.get("genre_ids", [])))
            movies_count += 1
    return movies_count

"""TMDb sąsaja (architektūra: Langai / Filmų turinio posistemė / TMDb sąsaja).

Išorinės TMDb API užklausos. Duomenis į DB įrašo Duomenų kontrolės valdiklis.
"""
import os

import requests
from dotenv import load_dotenv

BASE = "https://api.themoviedb.org/3"


class TMDbKlaida(Exception):
    pass


class TMDbSasaja:
    def __init__(self):
        load_dotenv()
        token = os.environ.get("TMDB_TOKEN")
        if not token:
            raise TMDbKlaida("TMDB_TOKEN not found in environment variables.")
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {token}"})

    def gauti(self, kelias, **parametrai):
        r = self.session.get(f"{BASE}/{kelias}", params=parametrai, timeout=10)
        r.raise_for_status()
        return r.json()

    def filmu_zanrai(self):
        return self.gauti("genre/movie/list")["genres"]

    def populiarus_filmai(self, puslapis):
        return self.gauti("movie/popular", page=puslapis)["results"]

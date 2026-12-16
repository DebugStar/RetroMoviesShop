"""Modeliai (architektūra: paketas „Modeliai“). Vienas failas – viena esybė.

DB lentelių ir stulpelių pavadinimai atitinka esybių klasių diagramą (db_table, db_column).
"""
# Išvardijimai
from .raiska import Raiska
from .vaidmuo import Vaidmuo
from .paskyros_aktyvumas import PaskyrosAktyvumas

# Naudotojai
from .naudotojas import Naudotojas, NaudotojasManager, prideti_vaidmeni
from .klientas import Klientas
from .moderatorius import Moderatorius
from .administratorius import Administratorius

# Filmų katalogas
from .zanras import Zanras
from .kalba import Kalba
from .subtitrai import Subtitrai
from .asmuo import Asmuo
from .filmas import Filmas, FilmoZanrai, FilmoKalbos, FilmoSubtitrai
from .asmens_vaidmuo import AsmensVaidmuo

# Atsiliepimai ir rekomendacijos
from .atsiliepimas import Atsiliepimas
from .uzklausa import Uzklausa
from .patinkantis_filmas import PatinkantisFilmas
from .rekomendacija import Rekomendacija

# Užsakymai ir prenumeratos
from .krepselis import Krepselis, KrepselioFilmai
from .uzsakymas import Uzsakymas
from .nuolaida import Nuolaida
from .prenumeratos_planas import PrenumeratosPlanas
from .mokejimas import Mokejimas
from .prenumerata import Prenumerata

__all__ = [
    "Raiska", "Vaidmuo", "PaskyrosAktyvumas",
    "Naudotojas", "NaudotojasManager", "prideti_vaidmeni", "Klientas", "Moderatorius", "Administratorius",
    "Zanras", "Kalba", "Subtitrai", "Asmuo", "Filmas", "FilmoZanrai", "FilmoKalbos", "FilmoSubtitrai",
    "AsmensVaidmuo", "Atsiliepimas", "Uzklausa", "PatinkantisFilmas", "Rekomendacija",
    "Krepselis", "KrepselioFilmai", "Uzsakymas", "Nuolaida", "PrenumeratosPlanas", "Mokejimas", "Prenumerata",
]

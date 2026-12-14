"""Modeliai – prenumeratų posistemės esybės (Deimantė Mišeikytė).

Lentelių ir stulpelių pavadinimai sutampa su script.ddl (db_table, db_column).
Ryšiai su kitų posistemių esybėmis: Klientas/Naudotojas – Django naudotojas (auth_user),
Administratorius – esamas modelis Administrator, Užsakymas – esamas modelis Order.
"""
from .raiska import Raiska
from .prenumeratos_planas import PrenumeratosPlanas
from .mokejimas import Mokejimas
from .prenumerata import Prenumerata

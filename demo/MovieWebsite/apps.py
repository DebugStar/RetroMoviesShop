import os
import sys
from django.apps import AppConfig

class MoviewebsiteConfig(AppConfig):
    name = 'MovieWebsite'

    def ready(self):
        from . import signals

        # Start timer only when running the server (not during migrate/test)
        if "runserver" in sys.argv and (
            os.environ.get("RUN_MAIN") == "true" or "--noreload" in sys.argv
        ):
            from .langai.filmu_turinio_posisteme import laikmacio_sasaja
            laikmacio_sasaja.paleisti()
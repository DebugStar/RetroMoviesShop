"""Laikmačio sąsaja (architektūra: Langai / Filmų turinio posistemė / Laikmačio sąsaja).

Kas valandą iškviečia Filmų rekomendacijų valdiklį, kuris atnaujina rekomendacijas.
"""
import threading
import time

# Run recommendation timer every 1 hour (change to 60 for quick demo)
RECOMMENDATION_INTERVAL = 3600


def paleisti():
    def ciklas():
        from django.db import close_old_connections
        from ...valdikliai import filmu_rekomendaciju_valdiklis

        while True:
            time.sleep(RECOMMENDATION_INTERVAL)
            try:
                close_old_connections()
                kiekis = filmu_rekomendaciju_valdiklis.generuoti_rekomendacijas()
                print(f"[Laikmatis] Recommendations generated for {kiekis} user(s).")
            except Exception as e:
                print(f"[Recommendation timer] Error: {e}")

    threading.Thread(target=ciklas, daemon=True).start()

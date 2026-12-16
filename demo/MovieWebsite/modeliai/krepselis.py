"""Krepšelis (lentelė krepselis) ir sąryšio lentelė KrepselioFilmai."""
from django.db import models


class Krepselis(models.Model):
    """Krepselis. Krepšelis laikomas užsakytu, kai jam sukurtas Užsakymas."""
    id = models.BigAutoField(primary_key=True, db_column="id_krepselis")
    user = models.ForeignKey("MovieWebsite.Klientas", on_delete=models.CASCADE, related_name="carts",
                             db_column="fk_klientasid_naudotojas")
    movies = models.ManyToManyField("MovieWebsite.Filmas", blank=True, related_name="carts", through="KrepselioFilmai")
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0, db_column="suma")
    quantity = models.PositiveIntegerField(default=0, db_column="kiekis")

    class Meta:
        db_table = "krepselis"

    def __str__(self):
        return f"Cart #{self.pk} ({self.user.username})"


class KrepselioFilmai(models.Model):
    cart = models.ForeignKey("MovieWebsite.Krepselis", on_delete=models.CASCADE, db_column="fk_krepselisid_krepselis")
    movie = models.ForeignKey("MovieWebsite.Filmas", on_delete=models.CASCADE, db_column="fk_filmasid_filmas")

    class Meta:
        db_table = "krepseliofilmai"
        unique_together = [("cart", "movie")]

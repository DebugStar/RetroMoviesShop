"""Užsakymas (lentelė uzsakymas)."""
from django.db import models
from django.utils import timezone


class Uzsakymas(models.Model):
    """Uzsakymas. Apmokėjimo duomenys saugomi esybėje Mokejimas."""
    PENDING, PAID = "Pending", "Paid"

    id = models.BigAutoField(primary_key=True, db_column="id_uzsakymas")
    user = models.ForeignKey("MovieWebsite.Klientas", on_delete=models.CASCADE, related_name="orders",
                             db_column="fk_klientasid_naudotojas")
    cart = models.OneToOneField("MovieWebsite.Krepselis", on_delete=models.CASCADE, related_name="order",
                                db_column="fk_krepselisid_krepselis")
    order_number = models.PositiveIntegerField(unique=True, db_column="uzsakymo_numeris")
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0, db_column="suma")
    created_at = models.DateField(default=timezone.localdate, db_column="data")
    status = models.CharField(max_length=255, default=PENDING, blank=True, null=True, db_column="busena")
    is_gift = models.BooleanField(default=False, db_column="dovana")
    gift_email = models.EmailField(max_length=255, blank=True, null=True, db_column="gavejo_el_pastas")

    class Meta:
        db_table = "uzsakymas"

    def __str__(self):
        return f"Order #{self.order_number} ({self.user.username})"

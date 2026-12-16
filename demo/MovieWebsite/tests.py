from datetime import timedelta
from decimal import Decimal
from unittest.mock import Mock, patch
from datetime import date
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import Zanras, Filmas, PatinkantisFilmas, Rekomendacija, Krepselis, Uzsakymas, Nuolaida, Klientas

User = get_user_model()


class FiveTasksTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="client", password="password123")
        self.admin = User.objects.create_user(
            username="admin", password="password123", is_staff=True
        )
        self.genre = Zanras.objects.create(name="Action")
        self.movie1 = Filmas.objects.create(title="Die Hard", release_date=date(1988, 7, 15), rating=Decimal("8.2"))
        self.movie2 = Filmas.objects.create(title="Terminator", release_date=date(1984, 10, 26), rating=Decimal("8.1"))
        self.movie1.genres.add(self.genre)
        self.movie2.genres.add(self.genre)

    def test_like_movie(self):
        self.client.login(username="client", password="password123")
        url = reverse("toggle_like_movie", args=[self.movie1.pk])

        self.client.post(url)
        self.movie1.refresh_from_db()
        self.assertTrue(PatinkantisFilmas.objects.filter(user=self.user, movie=self.movie1).exists())
        self.assertEqual(self.movie1.likes_count, 1)

        self.client.post(url)
        self.movie1.refresh_from_db()
        self.assertFalse(PatinkantisFilmas.objects.filter(user=self.user, movie=self.movie1).exists())
        self.assertEqual(self.movie1.likes_count, 0)

    def test_generate_recommendations(self):
        PatinkantisFilmas.objects.create(user=Klientas.objects.get(pk=self.user.pk), movie=self.movie1)
        call_command("generate_recommendations")

        recs = Rekomendacija.objects.filter(user=self.user)
        self.assertEqual(recs.count(), 1)
        self.assertEqual(recs.first().movie, self.movie2)

    def test_admin_add_discount(self):
        self.client.login(username="admin", password="password123")
        today = timezone.localdate()
        data = {
            "code": "RETRO20",
            "percent": 20,
            "valid_from": today,
            "valid_to": today + timedelta(days=7),
        }
        res = self.client.post(reverse("discount_add"), data)
        self.assertEqual(res.status_code, 302)
        self.assertTrue(Nuolaida.objects.filter(code="RETRO20").exists())

        # Duplicate code should fail validation
        res2 = self.client.post(reverse("discount_add"), data)
        self.assertEqual(res2.status_code, 200)
        self.assertEqual(Nuolaida.objects.filter(code="RETRO20").count(), 1)

    def test_apply_discount_and_order_history(self):
        self.client.login(username="client", password="password123")
        today = timezone.localdate()
        Nuolaida.objects.create(
            code="SAVE10",
            percent=10,
            valid_from=today - timedelta(days=1),
            valid_to=today + timedelta(days=5),
        )
        Nuolaida.objects.create(
            code="OLD50",
            percent=50,
            valid_from=today - timedelta(days=10),
            valid_to=today - timedelta(days=2),
        )

        # Add movie to cart and create order
        self.client.post(reverse("add_to_cart", args=[self.movie1.pk]))
        self.client.post(reverse("create_order"))
        user_order = Uzsakymas.objects.get(user=self.user)
        self.assertEqual(user_order.total, Decimal("9.99"))

        # Expired code should not change total
        self.client.post(reverse("discount_apply", args=[user_order.pk]), {"code": "OLD50"})
        user_order.refresh_from_db()
        self.assertEqual(user_order.total, Decimal("9.99"))

        # Valid code should reduce total by 10%
        self.client.post(reverse("discount_apply", args=[user_order.pk]), {"code": "SAVE10"})
        user_order.refresh_from_db()
        self.assertEqual(user_order.total, Decimal("8.99"))

        # Order history should display the order
        res = self.client.get(reverse("history"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, f"#{user_order.order_number}")
        self.assertContains(res, "SAVE10")

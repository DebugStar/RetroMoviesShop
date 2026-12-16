"""Prenumeratų posistemės testai (Deimantė Mišeikytė). Paleisti: python manage.py test MovieWebsite"""
from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .langai.naudotojo_posisteme import paypal_sasaja
from .models import Administratorius, Klientas

User = get_user_model()
from .modeliai import Mokejimas, Prenumerata, PrenumeratosPlanas, Raiska


class PrenumeratosPosistemesTests(TestCase):
    """Prenumeratos posistemė (Deimantė Mišeikytė): PA 2.27–2.30."""

    def setUp(self):
        self.admin = User.objects.create_user(username="admin", password="pw123456", is_staff=True)
        self.admin_profile = Administratorius.objects.get(pk=self.admin.pk)
        self.klientas_user = User.objects.create_user(username="client", email="client@example.com",
                                                            password="pw123456")
        self.klientas = Klientas.objects.get(pk=self.klientas_user.pk)

    def _planas(self, **kw):
        duomenys = {"pavadinimas": "Basic", "kaina": Decimal("4.99"), "trukme_dienomis": 30,
                    "maksimali_raiska_id": Raiska.R1080P, "administratorius": self.admin_profile}
        duomenys.update(kw)
        return PrenumeratosPlanas.objects.create(**duomenys)

    # --- Peržiūrėti prenumeratos planų sąrašą -------------------------------
    def test_tuscias_sarasas_rodo_pranesima(self):
        res = self.client.get(reverse("subscriptions"))
        self.assertTemplateUsed(res, "naudotojo_posisteme/prenumeratos_planu_saraso_langas.html")
        self.assertContains(res, "There are no subscription plans at the moment.")

    def test_klientas_mato_planus_ir_pasirinkimo_mygtuka(self):
        planas = self._planas()
        self.client.login(username="client", password="pw123456")
        res = self.client.get(reverse("subscriptions"))
        self.assertContains(res, "Basic")
        self.assertContains(res, reverse("subscription_pay", args=[planas.pk]))
        self.assertNotContains(res, reverse("subscription_plan_edit", args=[planas.pk]))

    def test_administratoriaus_uzklausa_apdoroja_administravimo_valdiklis(self):
        planas = self._planas()
        self.client.login(username="admin", password="pw123456")
        res = self.client.get(reverse("subscriptions"))
        self.assertTemplateUsed(res, "administratoriu_posisteme/prenumeratos_planu_saraso_langas.html")
        self.assertContains(res, reverse("subscription_plan_add"))
        self.assertContains(res, reverse("subscription_plan_edit", args=[planas.pk]))

    # --- Sukurti / redaguoti prenumeratos planą -------------------------------
    def test_administratorius_sukuria_plana(self):
        self.client.login(username="admin", password="pw123456")
        res = self.client.post(reverse("subscription_plan_add"), {
            "pavadinimas": "Premium", "kaina": "9.99", "trukme_dienomis": "30", "maksimali_raiska": Raiska.R4K,
        })
        self.assertRedirects(res, reverse("subscriptions"), fetch_redirect_response=False)
        planas = PrenumeratosPlanas.objects.get(pavadinimas="Premium")
        self.assertEqual(planas.administratorius, self.admin_profile)
        self.assertEqual(planas.maksimali_raiska_id, Raiska.R4K)

    def test_loginės_klaidos_neissaugomos(self):
        self._planas(pavadinimas="Basic")
        self.client.login(username="admin", password="pw123456")
        blogi = [
            {"pavadinimas": "Zero", "kaina": "0", "trukme_dienomis": "30"},
            {"pavadinimas": "Neg", "kaina": "5", "trukme_dienomis": "0"},
            {"pavadinimas": "basic", "kaina": "5", "trukme_dienomis": "30"},  # pavadinimas jau yra
            {"pavadinimas": "", "kaina": "5", "trukme_dienomis": "30"},
        ]
        for duomenys in blogi:
            res = self.client.post(reverse("subscription_plan_add"), duomenys)
            self.assertEqual(res.status_code, 200, duomenys)
        self.assertEqual(PrenumeratosPlanas.objects.count(), 1)

    def test_administratorius_redaguoja_plana(self):
        planas = self._planas()
        self.client.login(username="admin", password="pw123456")
        res = self.client.get(reverse("subscription_plan_edit", args=[planas.pk]))
        self.assertContains(res, 'value="Basic"')
        self.client.post(reverse("subscription_plan_edit", args=[planas.pk]), {
            "pavadinimas": "Basic", "kaina": "5.49", "trukme_dienomis": "31", "maksimali_raiska": "",
        })
        planas.refresh_from_db()
        self.assertEqual((planas.kaina, planas.trukme_dienomis, planas.maksimali_raiska), (Decimal("5.49"), 31, None))

    def test_klientas_negali_kurti_planu(self):
        self.client.login(username="client", password="pw123456")
        res = self.client.post(reverse("subscription_plan_add"), {"pavadinimas": "X", "kaina": "1",
                                                                   "trukme_dienomis": "1"})
        self.assertEqual(res.status_code, 302)
        self.assertFalse(PrenumeratosPlanas.objects.exists())

    # --- Užsakyti prenumeratos planą -------------------------------------------
    @patch.object(paypal_sasaja, "capture_payment")
    @patch.object(paypal_sasaja, "sukurti_mokejima", return_value=("PAY123", "https://paypal.test/approve"))
    def test_sekmingas_uzsakymas(self, sukurti, capture):
        planas = self._planas()
        self.client.login(username="client", password="pw123456")

        res = self.client.get(reverse("subscription_pay", args=[planas.pk]))
        self.assertTemplateUsed(res, "naudotojo_posisteme/mokejimo_langas.html")
        self.assertContains(res, "4.99")

        res = self.client.post(reverse("subscription_pay", args=[planas.pk]))
        self.assertRedirects(res, "https://paypal.test/approve", fetch_redirect_response=False)
        self.assertEqual(sukurti.call_args.kwargs["suma"], Decimal("4.99"))
        mokejimas = Mokejimas.objects.get(transakcijos_numeris="PAY123")
        self.assertEqual((mokejimas.busena, mokejimas.uzsakymas), (Mokejimas.LAUKIAMAS, None))

        res = self.client.get(reverse("subscription_pay_return", args=[planas.pk]) + "?token=PAY123")
        self.assertRedirects(res, reverse("subscriptions"), fetch_redirect_response=False)
        capture.assert_called_once_with("PAY123", Decimal("4.99"))

        mokejimas.refresh_from_db()
        self.assertEqual(mokejimas.busena, Mokejimas.IVYKDYTAS)
        prenumerata = Prenumerata.objects.get(klientas=self.klientas)
        siandien = timezone.localdate()
        self.assertEqual((prenumerata.planas, prenumerata.mokejimas), (planas, mokejimas))
        self.assertEqual(prenumerata.pradzios_data, siandien)
        self.assertEqual(prenumerata.pabaigos_data, siandien + timedelta(days=30))
        self.assertEqual(prenumerata.uzsakymo_data, siandien)

       

        # Pakartotinis grįžimas su tuo pačiu token nesukuria antros prenumeratos
        self.client.get(reverse("subscription_pay_return", args=[planas.pk]) + "?token=PAY123")
        self.assertEqual(Prenumerata.objects.count(), 1)

    @patch.object(paypal_sasaja, "capture_payment", side_effect=paypal_sasaja.PayPalError("Payment was not completed."))
    @patch.object(paypal_sasaja, "sukurti_mokejima", return_value=("PAY999", "https://paypal.test/approve"))
    def test_nepavykes_mokejimas_leidzia_bandyti_dar_karta(self, sukurti, capture):
        planas = self._planas()
        self.client.login(username="client", password="pw123456")
        self.client.post(reverse("subscription_pay", args=[planas.pk]))
        res = self.client.get(reverse("subscription_pay_return", args=[planas.pk]) + "?token=PAY999")
        self.assertRedirects(res, reverse("subscription_pay", args=[planas.pk]), fetch_redirect_response=False)
        self.assertEqual(Mokejimas.objects.get(transakcijos_numeris="PAY999").busena, Mokejimas.NEPAVYKES)
        self.assertFalse(Prenumerata.objects.exists())

    def test_svetimas_ar_neteisingas_token_atmetamas(self):
        planas = self._planas()
        Mokejimas.objects.create(klientas=Klientas.objects.get(pk=self.admin.pk), suma=planas.kaina, transakcijos_numeris="OTHER")
        self.client.login(username="client", password="pw123456")
        for token in ("", "WRONG", "OTHER"):
            self.client.get(reverse("subscription_pay_return", args=[planas.pk]) + f"?token={token}")
        self.assertFalse(Prenumerata.objects.exists())

    @patch.object(paypal_sasaja, "capture_payment")
    @patch.object(paypal_sasaja, "sukurti_mokejima", return_value=("CHEAP", "https://paypal.test/approve"))
    def test_negalima_apmoketi_pigaus_plano_ir_gauti_brangu(self, sukurti, capture):
        pigus = self._planas(pavadinimas="Cheap", kaina=Decimal("1.00"))
        brangus = self._planas(pavadinimas="Expensive", kaina=Decimal("20.00"))
        self.client.login(username="client", password="pw123456")
        self.client.post(reverse("subscription_pay", args=[pigus.pk]))
        self.client.get(reverse("subscription_pay_return", args=[brangus.pk]) + "?token=CHEAP")
        self.assertFalse(Prenumerata.objects.exists())
        capture.assert_not_called()

    def test_atsaukimas(self):
        planas = self._planas()
        Mokejimas.objects.create(klientas=self.klientas, suma=planas.kaina, transakcijos_numeris="CANCEL1")
        self.client.login(username="client", password="pw123456")
        res = self.client.get(reverse("subscription_pay_cancel", args=[planas.pk]) + "?token=CANCEL1")
        self.assertRedirects(res, reverse("subscription_pay", args=[planas.pk]), fetch_redirect_response=False)
        self.assertEqual(Mokejimas.objects.get(transakcijos_numeris="CANCEL1").busena, Mokejimas.ATSAUKTAS)

    def test_galiojanti_prenumerata_pratesiama(self):
        planas = self._planas()
        siandien = timezone.localdate()
        mokejimas = Mokejimas.objects.create(klientas=self.klientas, suma=planas.kaina, transakcijos_numeris="A",
                                             busena=Mokejimas.IVYKDYTAS)
        Prenumerata.objects.create(klientas=self.klientas, planas=planas, mokejimas=mokejimas,
                                   pradzios_data=siandien - timedelta(days=10),
                                   pabaigos_data=siandien + timedelta(days=20))
        pradzia, pabaiga = Prenumerata.apskaiciuoti_laikotarpi(self.klientas, planas)
        self.assertEqual(pradzia, siandien + timedelta(days=20))
        self.assertEqual(pabaiga, siandien + timedelta(days=50))

    def test_uzsakymui_reikia_prisijungti(self):
        planas = self._planas()
        res = self.client.get(reverse("subscription_pay", args=[planas.pk]))
        self.assertEqual(res.status_code, 302)
        self.assertIn(reverse("login"), res["Location"])

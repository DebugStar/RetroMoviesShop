"""Naudotojo valdiklis – prenumeratų dalis (Deimantė Mišeikytė).

PA: peržiūrėti prenumeratos planų sąrašą (2.29, 3.1 pav.), užsakyti prenumeratos planą (2.30, 3.6 pav.).
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from ..langai.naudotojo_posisteme import paypal_sasaja
from ..modeliai import Mokejimas, Prenumerata, PrenumeratosPlanas
from . import administravimo_valdiklis

PRENUMERATOS_PLANU_SARASO_LANGAS = "naudotojo_posisteme/prenumeratos_planu_saraso_langas.html"
MOKEJIMO_LANGAS = "naudotojo_posisteme/mokejimo_langas.html"


def prenumeratos_planu_sarasas(request):
    """PA „Peržiūrėti prenumeratos planų sąrašą“ (2.29, 3.1 pav.).

    Administratoriui tas pats langas pasiekiamas iš pagrindinio lango, bet jo užklausą
    apdoroja Administravimo valdiklis (3.2 pav.).
    """
    if request.user.is_authenticated and request.user.is_staff:
        return administravimo_valdiklis.prenumeratos_planu_sarasas(request)

    planai = PrenumeratosPlanas.objects.select_related("maksimali_raiska")
    galiojanti_iki = None
    if request.user.is_authenticated:
        paskutine = (Prenumerata.objects
                     .filter(klientas=request.user, pabaigos_data__gt=timezone.localdate())
                     .order_by("-pabaigos_data").first())
        galiojanti_iki = paskutine.pabaigos_data if paskutine else None
    return render(request, PRENUMERATOS_PLANU_SARASO_LANGAS, {
        "planai": planai,
        "galiojanti_iki": galiojanti_iki,
    })


@login_required
def prenumeratos_plano_uzsakymas(request, plano_id):
    """PA „Užsakyti prenumeratos planą“ (2.30, 3.6 pav.): pateikiamas mokėjimo langas,
    patvirtinus – sukuriamas PayPal mokėjimas ir klientas nukreipiamas į PayPal."""
    planas = get_object_or_404(PrenumeratosPlanas.objects.select_related("maksimali_raiska"), pk=plano_id)
    klientas = request.user
    pradzia, pabaiga = Prenumerata.apskaiciuoti_laikotarpi(klientas, planas)

    if request.method == "POST":
        try:
            paypal_id, approve_url = paypal_sasaja.sukurti_mokejima(
                suma=planas.kaina,
                aprasymas=f"Retro Movie Shop subscription: {planas}",
                nuoroda=f"PLAN-{planas.pk}",
                return_url=request.build_absolute_uri(reverse("subscription_pay_return", args=[planas.pk])),
                cancel_url=request.build_absolute_uri(reverse("subscription_pay_cancel", args=[planas.pk])),
            )
        except paypal_sasaja.PayPalError as e:
            messages.error(request, str(e))
            return redirect("subscription_pay", plano_id=planas.pk)

        Mokejimas.objects.create(
            klientas=klientas,
            suma=planas.kaina,
            valiuta="EUR",
            busena=Mokejimas.LAUKIAMAS,
            transakcijos_numeris=paypal_id,
        )
        return redirect(approve_url)

    return render(request, MOKEJIMO_LANGAS, {
        "planas": planas,
        "suma": planas.kaina,
        "pradzia": pradzia,
        "pabaiga": pabaiga,
    })


@login_required
def prenumeratos_mokejimo_grizimas(request, plano_id):
    """PayPal grąžina klientą čia (?token=<PayPal ID>): mokėjimas patvirtinamas (capture),
    išsaugomas Mokėjimas ir įrašoma Prenumerata pagal plano trukmę."""
    planas = get_object_or_404(PrenumeratosPlanas, pk=plano_id)
    klientas = request.user
    token = request.GET.get("token", "")
    mokejimas = Mokejimas.objects.filter(
        klientas=klientas, transakcijos_numeris=token, uzsakymas__isnull=True, busena=Mokejimas.LAUKIAMAS,
    ).first() if token else None

    if mokejimas is None or mokejimas.suma != planas.kaina:
        messages.error(request, "Invalid payment.")
        return redirect("subscriptions")

    try:
        paypal_sasaja.capture_payment(token, planas.kaina)
    except paypal_sasaja.PayPalError as e:
        mokejimas.busena = Mokejimas.NEPAVYKES
        mokejimas.save(update_fields=["busena"])
        messages.error(request, f"{e} You can try to pay again.")
        return redirect("subscription_pay", plano_id=planas.pk)

    with transaction.atomic():
        mokejimas.busena = Mokejimas.IVYKDYTAS
        mokejimas.data = timezone.localdate()
        mokejimas.save(update_fields=["busena", "data"])
        pradzia, pabaiga = Prenumerata.apskaiciuoti_laikotarpi(klientas, planas)
        Prenumerata.objects.create(
            klientas=klientas, planas=planas, mokejimas=mokejimas,
            pradzios_data=pradzia, pabaigos_data=pabaiga,
        )

    messages.success(
        request,
        f"Subscription \"{planas}\" has been paid! It is valid from {pradzia:%Y-%m-%d} until {pabaiga:%Y-%m-%d}.",
    )
    return redirect("subscriptions")


@login_required
def prenumeratos_mokejimo_atsaukimas(request, plano_id):
    planas = get_object_or_404(PrenumeratosPlanas, pk=plano_id)
    token = request.GET.get("token", "")
    if token:
        Mokejimas.objects.filter(
            klientas=request.user, transakcijos_numeris=token, busena=Mokejimas.LAUKIAMAS,
        ).update(busena=Mokejimas.ATSAUKTAS)
    messages.info(request, "Payment was cancelled.")
    return redirect("subscription_pay", plano_id=planas.pk)
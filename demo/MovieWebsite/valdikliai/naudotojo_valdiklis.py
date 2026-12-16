"""Naudotojo valdiklis: registracija, profilis, krepšelis, užsakymas ir jo apmokėjimas, prenumeratos.

Prenumeratų dalis (Deimantė Mišeikytė):

PA: peržiūrėti prenumeratos planų sąrašą (2.29, 3.1 pav.), užsakyti prenumeratos planą (2.30, 3.6 pav.).
"""
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from ..forms import OrderEditForm, RegisterForm, UserForm
from ..langai.naudotojo_posisteme import paypal_sasaja
from ..models import (
    Filmas, Krepselis, Mokejimas, Naudotojas, Prenumerata, PrenumeratosPlanas, Uzsakymas,
)
from . import administravimo_valdiklis
from ._bendra import MOVIE_PRICE, can_moderate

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
    klientas = request.user.klientas_obj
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
    klientas = request.user.klientas_obj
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

def register(request):
    """Registracijos langas: sukuriamas Klientas."""
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("home")
    else:
        form = RegisterForm()
    return render(request, "naudotojo_posisteme/registracijos_langas.html", {"form": form})


# --- Profilis, krepšelis, užsakymas ir jo apmokėjimas ---

@login_required
def profile(request, username):
    profile_user = get_object_or_404(Naudotojas, username=username)
    can_block = can_moderate(request.user) and request.user != profile_user
    langas = ("moderatoriaus_posisteme/kliento_profilio_langas.html" if can_block
              else "naudotojo_posisteme/profilio_langas.html")

    return render(request, langas, {
        "profile_user": profile_user,
        "can_block": can_block,
    })



@login_required
def edit_profile(request):
    if request.method == "POST":
        user_form = UserForm(request.POST, instance=request.user)
        if user_form.is_valid():
            user_form.save()
            messages.success(request, "Profile updated.")
            return redirect("profile", username=request.user.username)
    else:
        user_form = UserForm(instance=request.user)
    return render(request, "naudotojo_posisteme/profilio_redagavimo_langas.html", {
        "user_form": user_form,
    })



def _get_active_cart(user):
    """Aktyvus krepšelis – krepšelis, kuriam dar nesukurtas užsakymas."""
    klientas = user.klientas_obj
    cart = Krepselis.objects.filter(user=klientas, order__isnull=True).first()
    if cart is None:
        cart = Krepselis.objects.create(user=klientas)
    return cart



def _update_cart_totals(cart):
    cart.quantity = cart.movies.count()
    cart.total = MOVIE_PRICE * cart.quantity
    cart.save()



# Client: add movie to active cart
@login_required
@require_POST
def add_to_cart(request, pk):
    movie = Filmas.objects.filter(pk=pk).first()

    if movie is None:
        messages.error(request, "This movie does not exist.")
        return redirect("movies")

    cart = _get_active_cart(request.user)
    if cart.movies.filter(pk=movie.pk).exists():
        messages.info(request, f"\"{movie.title}\" is already in your cart.")
    else:
        cart.movies.add(movie)
        _update_cart_totals(cart)
        messages.success(request, f"\"{movie.title}\" added to your cart.")

    return redirect("order")



# Client: remove movie from active cart
@login_required
def remove_from_cart(request, pk):
    cart = _get_active_cart(request.user)
    movie = cart.movies.filter(pk=pk).first()

    if movie is None:
        messages.error(request, "This movie is not in your cart.")
        return redirect("order")

    if request.method == "POST":
        cart.movies.remove(movie)
        _update_cart_totals(cart)
        messages.success(request, f"\"{movie.title}\" removed from your cart.")
        return redirect("order")

    return render(request, "naudotojo_posisteme/filmo_pasalinimo_is_krepselio_patvirtinimo_langas.html", {"item": movie})



@login_required
@require_POST
def create_order(request):
    cart = _get_active_cart(request.user)

    if cart.quantity == 0:
        messages.error(request, "Your cart is empty.")
        return redirect("order")

    with transaction.atomic():
        last_order = Uzsakymas.objects.order_by("-order_number").first()
        next_number = (last_order.order_number + 1) if last_order else 1001

        # Remove previous pending order (deleting its cart deletes the order too)
        Krepselis.objects.filter(order__user=request.user, order__status="Pending").delete()

        new_order = Uzsakymas(
            user=cart.user,
            cart=cart,
            order_number=next_number,
            total=cart.total,
            status=Uzsakymas.PENDING,
        )
        new_order.save()

    messages.success(request, f"Order #{next_number} created. You can apply a discount code or pay.")
    return redirect("order")



# Client: edit a pending order
@login_required
def order_edit(request, order_id):
    user_order = get_object_or_404(Uzsakymas, pk=order_id, user=request.user)

    if user_order.status != "Pending":
        messages.error(request, "Only pending orders can be edited.")
        return redirect("order")

    if request.method == "POST":
        form = OrderEditForm(request.POST, instance=user_order)

        movie_ids = [i for i in request.POST.getlist("movies") if i.isdigit()]
        selected_movies = list(user_order.cart.movies.filter(pk__in=movie_ids))

        if not selected_movies:
            form.add_error(None, "An order must contain at least one movie.")

        if form.is_valid():
            with transaction.atomic():
                user_order = form.save(commit=False)

                cart = user_order.cart
                cart.movies.set(selected_movies)
                _update_cart_totals(cart)

                total = cart.total
                if hasattr(user_order, "discount"):
                    multiplier = Decimal(str(1 - user_order.discount.percent / 100))
                    total = (total * multiplier).quantize(Decimal("0.01"))
                user_order.total = total
                user_order.save()

            messages.success(request, f"Order #{user_order.order_number} updated.")
            return redirect("order")

        messages.error(request, "Order data is invalid.")
    else:
        form = OrderEditForm(instance=user_order)

    return render(request, "naudotojo_posisteme/uzsakymo_redagavimo_langas.html", {"form": form, "order": user_order})



# Client: see order details
@login_required
def order(request):
    cart = _get_active_cart(request.user)
    pending_order = (
        Uzsakymas.objects.filter(user=request.user, status="Pending")
        .select_related("cart", "discount")
        .prefetch_related("cart__movies")
        .first()
    )

    return render(request, "naudotojo_posisteme/krepselio_langas.html", {
        "cart": cart,
        "cart_movies": cart.movies.all(),
        "pending_order": pending_order,
        "movie_price": MOVIE_PRICE,
    })



def _check_payment_data(user_order):
    if not user_order.cart.movies.exists():
        return "Your order is empty."
    return None



def _payment_for(user_order, transaction_number):
    """Užsakymo Mokėjimas (Mokejimas.fk_uzsakymasid_uzsakymas). Kartojant mokėjimą įrašas atnaujinamas."""
    mokejimas, _ = Mokejimas.objects.update_or_create(
        uzsakymas=user_order,
        defaults={
            "klientas": user_order.user,
            "suma": user_order.total,
            "valiuta": "EUR",
            "busena": Mokejimas.LAUKIAMAS,
            "transakcijos_numeris": transaction_number,
            "data": timezone.localdate(),
        },
    )
    return mokejimas



def _complete_payment(user_order, mokejimas):
    # 7. Update order data (paid)
    mokejimas.busena = Mokejimas.IVYKDYTAS
    mokejimas.data = timezone.localdate()
    mokejimas.save(update_fields=["busena", "data"])
    user_order.status = Uzsakymas.PAID
    user_order.save(update_fields=["status"])



def _paid_message(request, user_order):
    messages.success(request, f"Order #{user_order.order_number} has been paid! Here is your invoice.")



# Client: pay for a pending order
@login_required
def order_pay(request, order_id):
    user_order = get_object_or_404(Uzsakymas, pk=order_id, user=request.user)

    if user_order.status != "Pending":
        messages.info(request, "This order is already paid.")
        return redirect("order_invoice", order_id=user_order.pk)

    if request.method == "POST":
        error = _check_payment_data(user_order)
        if error:
            messages.error(request, error)
            return redirect("order_pay", order_id=user_order.pk)

        if user_order.total <= 0:
            _complete_payment(user_order, _payment_for(user_order, "FREE"))
            _paid_message(request, user_order)
            return redirect("order_invoice", order_id=user_order.pk)

        try:
            paypal_order_id, approve_url = paypal_sasaja.sukurti_mokejima(
                suma=user_order.total,
                aprasymas=f"Retro Movie Shop order #{user_order.order_number}",
                nuoroda=user_order.order_number,
                return_url=request.build_absolute_uri(reverse("order_pay_return", args=[user_order.pk])),
                cancel_url=request.build_absolute_uri(reverse("order_pay_cancel", args=[user_order.pk])),
            )
        except paypal_sasaja.PayPalError as e:
            messages.error(request, str(e))
            return redirect("order_pay", order_id=user_order.pk)

        _payment_for(user_order, paypal_order_id)

        return redirect(approve_url)

    return render(request, "naudotojo_posisteme/uzsakymo_langas.html", {
        "order": user_order,
        "movie_price": MOVIE_PRICE,
    })



@login_required
def order_pay_return(request, order_id):
    user_order = get_object_or_404(Uzsakymas, pk=order_id, user=request.user)
    paypal_order_id = request.GET.get("token", "")
    mokejimas = Mokejimas.objects.filter(uzsakymas=user_order, busena=Mokejimas.LAUKIAMAS).first()

    if (
        user_order.status != Uzsakymas.PENDING
        or not paypal_order_id
        or mokejimas is None
        or paypal_order_id != mokejimas.transakcijos_numeris
    ):
        messages.error(request, "Invalid payment.")
        return redirect("order")

    try:
        paypal_sasaja.capture_payment(paypal_order_id, user_order.total)
    except paypal_sasaja.PayPalError as e:
        mokejimas.busena = Mokejimas.NEPAVYKES
        mokejimas.save(update_fields=["busena"])
        messages.error(request, str(e))
        return redirect("order_pay", order_id=user_order.pk)

    _complete_payment(user_order, mokejimas)
    _paid_message(request, user_order)
    return redirect("order_invoice", order_id=user_order.pk)



@login_required
def order_pay_cancel(request, order_id):
    user_order = get_object_or_404(Uzsakymas, pk=order_id, user=request.user)
    Mokejimas.objects.filter(uzsakymas=user_order, busena=Mokejimas.LAUKIAMAS).update(busena=Mokejimas.ATSAUKTAS)
    messages.info(request, "Payment was cancelled.")
    return redirect("order_pay", order_id=user_order.pk)


"""Užsakymų istorijos valdiklis: užsakymų istorija ir sąskaita."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from ..models import (
    Uzsakymas,
)
from ._bendra import MOVIE_PRICE


# Client: view order history
@login_required
def history(request):
    orders = (
        Uzsakymas.objects.filter(user=request.user)
        .select_related("cart", "discount")
        .prefetch_related("cart__movies")
        .order_by("-created_at", "-id")
    )
    return render(request, "naudotojo_posisteme/uzsakymu_istorijos_langas.html", {"orders": orders})



# Client: see invoice of a paid order
@login_required
def order_invoice(request, order_id):
    user_order = get_object_or_404(Uzsakymas, pk=order_id, user=request.user, status="Paid")
    return render(request, "naudotojo_posisteme/saskaitos_langas.html", {
        "order": user_order,
        "movies": user_order.cart.movies.all(),
        "discount": getattr(user_order, "discount", None),
        "payment": getattr(user_order, "mokejimas", None),
        "movie_price": MOVIE_PRICE,
        "subtotal": user_order.cart.total,
        "discount_amount": user_order.cart.total - user_order.total,
    })


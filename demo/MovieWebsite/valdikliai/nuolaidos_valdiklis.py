"""Nuolaidos valdiklis: nuolaidos kodo pridėjimas (administratorius) ir pritaikymas užsakymui (klientas)."""
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from ..forms import (
    ApplyDiscountForm, DiscountForm,
)
from ..models import (
    Administratorius, Nuolaida, Uzsakymas,
)
from ._bendra import staff_required


# Admin: add a new discount code
@login_required
@staff_required
def discount_add(request):
    if request.method == "POST":
        form = DiscountForm(request.POST)
        if form.is_valid():
            admin_profile = Administratorius.objects.get(pk=request.user.pk)
            discount = form.save(commit=False)
            discount.created_by = admin_profile
            discount.save()
            messages.success(request, f"Discount code \"{discount.code}\" has been added.")
            return redirect("discount_add")
        messages.error(request, "Invalid discount data or code already exists.")
    else:
        form = DiscountForm()

    discounts = Nuolaida.objects.select_related("order").order_by("-added_at", "-id")
    return render(request, "administratoriu_posisteme/nuolaidos_kodo_pridejimo_langas.html", {"form": form, "discounts": discounts})



# Client: apply a discount code to a pending order
@login_required
def discount_apply(request, order_id):
    user_order = get_object_or_404(Uzsakymas, pk=order_id, user=request.user)

    if user_order.status != "Pending":
        messages.error(request, "Discount can only be applied to pending orders.")
        return redirect("order")

    if hasattr(user_order, "discount"):
        messages.info(request, "This order already has a discount code applied.")
        return redirect("order")

    if request.method == "POST":
        form = ApplyDiscountForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data["code"].strip()
            today = timezone.localdate()
            discount = Nuolaida.objects.filter(code__iexact=code).first()

            # Check if code exists, is unused, and within valid dates
            if (
                discount is not None
                and discount.order is None
                and discount.valid_from <= today <= discount.valid_to
            ):
                multiplier = Decimal(str(1 - discount.percent / 100))
                user_order.total = (user_order.total * multiplier).quantize(Decimal("0.01"))
                user_order.save(update_fields=["total"])
                discount.order = user_order
                discount.save(update_fields=["order"])
                messages.success(
                    request,
                    f"Discount \"{discount.code}\" (-{discount.percent}%) applied!",
                )
                return redirect("order")

            messages.error(request, "Discount code is invalid or expired.")
    else:
        form = ApplyDiscountForm()

    return render(request, "naudotojo_posisteme/nuolaidos_langas.html", {"form": form, "order": user_order})


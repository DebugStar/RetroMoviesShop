"""PayPal sąsaja prenumeratoms (architektūra: Langai / Naudotojo posistemė / PayPal sąsaja).
Naudoja esamo MovieWebsite/paypal.py prisijungimą ir capture_payment(); prideda bendrą
mokėjimo sukūrimą pagal sumą (esamas create_payment() priima tik užsakymą)."""
from ...paypal import PayPalError, _get_access_token, _post, capture_payment  # noqa: F401
from django.conf import settings


def sukurti_mokejima(suma, aprasymas, nuoroda, return_url, cancel_url):
    """Sukuria PayPal užsakymą. Grąžina (PayPal ID, nuoroda į PayPal mokėjimo puslapį)."""
    token = _get_access_token()
    res = _post(
        f"{settings.PAYPAL_API_BASE}/v2/checkout/orders",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "intent": "CAPTURE",
            "purchase_units": [{
                "reference_id": str(nuoroda),
                "description": aprasymas,
                "amount": {"currency_code": "EUR", "value": str(suma)},
            }],
            "payment_source": {"paypal": {"experience_context": {
                "brand_name": "Retro Movie Shop",
                "shipping_preference": "NO_SHIPPING",
                "user_action": "PAY_NOW",
                "return_url": return_url,
                "cancel_url": cancel_url,
            }}},
        },
    )
    if res.status_code not in (200, 201):
        raise PayPalError("PayPal could not create the payment.")
    data = res.json()
    for link in data.get("links", []):
        if link["rel"] in ("payer-action", "approve"):
            return data["id"], link["href"]
    raise PayPalError("PayPal did not return a payment page.")

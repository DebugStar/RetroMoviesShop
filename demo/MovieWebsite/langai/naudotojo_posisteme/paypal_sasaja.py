"""PayPal sąsaja (architektūra: Langai / Naudotojo posistemė / PayPal sąsaja).

Naudojama užsakymų ir prenumeratų apmokėjimui: sukurti_mokejima() sukuria PayPal mokėjimą,
capture_payment() jį patvirtina grįžus iš PayPal.
"""
from decimal import Decimal

import requests
from django.conf import settings


class PayPalError(Exception):
    pass


def _post(url, **kwargs):
    try:
        return requests.post(url, timeout=15, **kwargs)
    except requests.RequestException:
        raise PayPalError("Could not connect to PayPal.")


def _get_access_token():
    if not settings.PAYPAL_CLIENT_ID or not settings.PAYPAL_CLIENT_SECRET:
        raise PayPalError("PayPal is not configured.")

    res = _post(
        f"{settings.PAYPAL_API_BASE}/v1/oauth2/token",
        auth=(settings.PAYPAL_CLIENT_ID, settings.PAYPAL_CLIENT_SECRET),
        data={"grant_type": "client_credentials"},
    )
    if res.status_code != 200:
        raise PayPalError("Could not connect to PayPal.")
    return res.json()["access_token"]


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


def capture_payment(paypal_order_id, expected_total):
    token = _get_access_token()
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    order_url = f"{settings.PAYPAL_API_BASE}/v2/checkout/orders/{paypal_order_id}"

    try:
        res = requests.get(order_url, headers=headers, timeout=15)
    except requests.RequestException:
        raise PayPalError("Could not connect to PayPal.")
    if res.status_code != 200:
        raise PayPalError("PayPal payment was not found.")
    amount = res.json()["purchase_units"][0]["amount"]["value"]
    if Decimal(amount) != expected_total:
        raise PayPalError("The order total has changed. Please pay again.")

    res = _post(f"{order_url}/capture", headers=headers)
    data = res.json() if res.content else {}
    if res.status_code not in (200, 201) or data.get("status") != "COMPLETED":
        raise PayPalError("Payment was not completed.")

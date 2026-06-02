from typing import Any, Dict, Optional
import json
import logging

try:
    import razorpay
except Exception:
    razorpay = None

from app.core.config import settings

logger = logging.getLogger(__name__)


def get_client():
    if not razorpay:
        raise RuntimeError("razorpay package not installed")
    return razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


def create_payment_link(amount_inr: int, purpose: str, customer: Dict[str, Any], reference_id: Optional[str] = None) -> Dict[str, Any]:
    """Create a Razorpay payment link for simple subscription flow.

    amount_inr: amount in rupees
    customer: dict with "name", "email", "contact"
    """
    client = get_client()
    payload = {
        "amount": int(amount_inr) * 100,  # paise
        "currency": "INR",
        "accept_partial": False,
        "description": purpose,
        "customer": {
            "name": customer.get("name"),
            "email": customer.get("email"),
            "contact": customer.get("contact"),
        },
        "reference_id": reference_id,
        "notify": {"sms": True, "email": True},
        "reminder_enable": True,
    }

    resp = client.payment_link.create(data=payload)
    return resp


def verify_webhook_signature(body: bytes, signature: str) -> bool:
    """Verify Razorpay webhook signature using webhook secret from settings."""
    client = get_client()
    try:
        client.utility.verify_webhook_signature(body.decode('utf-8'), signature, settings.RAZORPAY_WEBHOOK_SECRET)
        return True
    except Exception as e:
        logger.exception("webhook signature verification failed: %s", e)
        return False

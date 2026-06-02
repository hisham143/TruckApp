import logging
from datetime import datetime
from typing import Any, Dict, List, Optional
from email.message import EmailMessage
import smtplib

from app.core.config import settings
from app.db.session import get_session
from app.models import Notification

logger = logging.getLogger(__name__)

firebase_app = None
firebase_client = None
try:
    import firebase_admin
    from firebase_admin import credentials, messaging
except ImportError:
    firebase_admin = None
    messaging = None

try:
    from twilio.rest import Client as TwilioClient
except ImportError:
    TwilioClient = None


def _init_firebase():
    global firebase_app
    if firebase_app is not None:
        return firebase_app
    if not settings.FIREBASE_CREDENTIALS_PATH:
        return None
    if not firebase_admin:
        raise RuntimeError("firebase-admin is not installed")
    cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
    firebase_app = firebase_admin.initialize_app(cred)
    return firebase_app


def _get_twilio_client():
    if not TwilioClient:
        raise RuntimeError("twilio is not installed")
    if not settings.TWILIO_ACCOUNT_SID or not settings.TWILIO_AUTH_TOKEN:
        raise RuntimeError("Twilio credentials are not configured")
    return TwilioClient(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)


async def _record_notification(merchant_id: Optional[str], customer_id: Optional[str], channel: str, payload: Dict[str, Any], delivered: bool):
    async with get_session() as session:
        note = Notification(
            merchant_id=merchant_id,
            customer_id=customer_id,
            channel=channel,
            payload=payload,
            delivered=delivered,
            created_at=datetime.utcnow(),
        )
        session.add(note)
        await session.commit()


def send_fcm(token: str, title: str, body: str, data: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    app = _init_firebase()
    if app is None:
        raise RuntimeError("Firebase app is not configured")
    message = messaging.Message(
        token=token,
        notification=messaging.Notification(title=title, body=body),
        data=data or {},
    )
    response = messaging.send(message)
    return {"message_id": response}


def send_email(to_email: str, subject: str, body: str, html: Optional[str] = None) -> Dict[str, Any]:
    if not settings.SMTP_HOST or not settings.SMTP_USER or not settings.SMTP_PASSWORD or not settings.SMTP_FROM_EMAIL:
        raise RuntimeError("SMTP settings are not configured")
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = settings.SMTP_FROM_EMAIL
    msg["To"] = to_email
    if html:
        msg.set_content(body)
        msg.add_alternative(html, subtype="html")
    else:
        msg.set_content(body)

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as smtp:
        smtp.starttls()
        smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        smtp.send_message(msg)
    return {"status": "sent"}


def send_sms(to_phone: str, body: str, whatsapp: bool = False) -> Dict[str, Any]:
    client = _get_twilio_client()
    from_number = settings.TWILIO_FROM_WHATSAPP if whatsapp else settings.TWILIO_FROM_SMS
    if whatsapp:
        to_address = f"whatsapp:{to_phone}"
        from_address = f"whatsapp:{from_number}"
    else:
        to_address = to_phone
        from_address = from_number
    message = client.messages.create(body=body, from_=from_address, to=to_address)
    return {"sid": message.sid, "status": message.status}


def get_campaign_templates() -> Dict[str, str]:
    return {
        "birthday": "Happy Birthday, {name}! Enjoy a special offer from {merchant}.",
        "weekend_offer": "Weekend treat: {discount} off on your next visit at {merchant}.",
        "festival_offer": "Celebrate {festival} with {merchant}! Use code {code} for savings.",
        "win_back": "We miss you! Come back to {merchant} and get {offer}.",
    }


def render_template(template_name: str, context: Dict[str, str]) -> str:
    templates = get_campaign_templates()
    template = templates.get(template_name)
    if not template:
        raise ValueError("Unknown template")
    return template.format(**context)


async def send_notification(
    merchant_id: Optional[str],
    customer_id: Optional[str],
    channel: str,
    destination: str,
    title: Optional[str],
    message: str,
    data: Optional[Dict[str, Any]] = None,
    whatsapp: bool = False,
) -> Dict[str, Any]:
    result = {"status": "failed"}
    try:
        if channel == "fcm":
            result = send_fcm(destination, title or "Grub Reward Hub", message, data={k: str(v) for k, v in (data or {}).items()})
        elif channel == "email":
            result = send_email(destination, title or "Grub Reward Hub", message)
        elif channel in ["sms", "whatsapp"]:
            result = send_sms(destination, message, whatsapp=(channel == "whatsapp"))
        else:
            raise ValueError("Unsupported channel")
        await _record_notification(merchant_id, customer_id, channel, {"destination": destination, "message": message, "data": data or {}}, True)
    except Exception as exc:
        logger.exception("Notification send failed: %s", exc)
        await _record_notification(merchant_id, customer_id, channel, {"destination": destination, "message": message, "error": str(exc)}, False)
        raise
    return result


async def send_campaign(
    merchant_id: str,
    customer_destinations: List[Dict[str, str]],
    channel: str,
    template_name: str,
    context: Dict[str, str],
    whatsapp: bool = False,
) -> Dict[str, Any]:
    body = render_template(template_name, context)
    results = []
    for dest in customer_destinations:
        customer_id = dest.get("customer_id")
        destination = dest.get("destination")
        try:
            res = await send_notification(merchant_id, customer_id, channel, destination, context.get("title"), body, data=context, whatsapp=whatsapp)
            results.append({"customer_id": customer_id, "destination": destination, "ok": True, "result": res})
        except Exception as exc:
            results.append({"customer_id": customer_id, "destination": destination, "ok": False, "error": str(exc)})
    return {"campaign": template_name, "results": results}

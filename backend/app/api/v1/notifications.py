from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Any, Dict, List, Optional

from app.services.notifications import send_notification, send_campaign, get_campaign_templates

router = APIRouter()


class NotificationRequest(BaseModel):
    merchant_id: Optional[str]
    customer_id: Optional[str]
    channel: str
    destination: str
    title: Optional[str] = None
    message: str
    data: Optional[Dict[str, Any]] = None
    whatsapp: Optional[bool] = False


class CampaignRequest(BaseModel):
    merchant_id: str
    channel: str
    template_name: str
    context: Dict[str, str]
    recipients: List[Dict[str, str]]
    whatsapp: Optional[bool] = False


@router.post("/send")
async def notify(payload: NotificationRequest):
    try:
        return await send_notification(
            payload.merchant_id,
            payload.customer_id,
            payload.channel,
            payload.destination,
            payload.title,
            payload.message,
            data=payload.data,
            whatsapp=payload.whatsapp,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/campaign")
async def campaign(payload: CampaignRequest):
    try:
        return await send_campaign(
            payload.merchant_id,
            payload.recipients,
            payload.channel,
            payload.template_name,
            payload.context,
            whatsapp=payload.whatsapp,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/templates")
async def templates():
    return get_campaign_templates()

from fastapi import APIRouter, Body, Request, Header, HTTPException, status
from pydantic import BaseModel
from typing import Optional
import json
from app.services.billing import create_payment_link, verify_webhook_signature
from app.db.session import get_session
from app.models import Subscription, SubscriptionPlan
from sqlalchemy.future import select
from datetime import datetime, timedelta

router = APIRouter()


class SubscribeIn(BaseModel):
    tenant_id: str
    merchant_id: str
    plan: str
    amount_inr: int
    customer_name: Optional[str] = None
    customer_email: Optional[str] = None
    customer_phone: Optional[str] = None


@router.post("/subscribe")
async def subscribe(payload: SubscribeIn):
    # Create subscription record (pending) and return payment link
    async with get_session() as session:
        sub = Subscription(tenant_id=payload.tenant_id, plan=payload.plan, plan_id=None, status="pending")
        session.add(sub)
        await session.commit()
        await session.refresh(sub)

        customer = {"name": payload.customer_name, "email": payload.customer_email, "contact": payload.customer_phone}
        link = create_payment_link(payload.amount_inr, f"Subscription: {payload.plan}", customer, reference_id=str(sub.id))

        return {"subscription_id": str(sub.id), "payment_link": link}


@router.post("/webhook")
async def webhook(request: Request, x_razorpay_signature: Optional[str] = Header(None)):
    body = await request.body()
    if not x_razorpay_signature:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing signature")

    valid = verify_webhook_signature(body, x_razorpay_signature)
    if not valid:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid signature")

    payload = await request.json()
    event = payload.get("event")

    # Handle payment link paid event for subscriptions
    if event == "payment_link.paid":
        # Attempt to find reference_id in payload to map to subscription
        try:
            pl = payload.get("payload", {}).get("payment", {})
            # payment_link info may be present
            ref = None
            if isinstance(pl, dict):
                # try common fields
                ref = (pl.get("reference_id") or pl.get("entity", {}).get("reference_id") or pl.get("payment_link", {}).get("reference_id"))
        except Exception:
            ref = None

        if not ref:
            return {"status": "ignored", "reason": "no reference_id", "event": event}

        # mark subscription active
        async with get_session() as session:
            sub_q = await session.execute(select(Subscription).where(Subscription.id == ref))
            sub = sub_q.scalars().first()
            if not sub:
                return {"status": "ignored", "reason": "subscription not found", "ref": ref}

                # set active and compute ends_at if plan_id exists
                sub.status = "active"
                now = datetime.utcnow()
                sub.starts_at = now
                if sub.plan_id:
                    plan_q = await session.execute(select(SubscriptionPlan).where(SubscriptionPlan.id == sub.plan_id))
                    plan = plan_q.scalars().first()
                    if plan:
                        # approximate months as 30 days per month
                        sub.ends_at = now + timedelta(days=30 * int(plan.duration_months or 1))

                await session.commit()
            return {"status": "ok", "subscription_id": str(sub.id)}

    return {"status": "ignored", "event": event}

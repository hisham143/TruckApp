from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.services.referral import generate_referral_code, resolve_referral, record_referral_join
from app.services.loyalty import get_points_balance
from app.services.qr import ensure_customer_qr
from app.db.session import get_session
from sqlalchemy.future import select
from app.models import Customer

router = APIRouter()


class ReferralCreateIn(BaseModel):
    merchant_id: str
    referrer_customer_id: str


class ReferralRegisterIn(BaseModel):
    merchant_id: str
    referral_code: str
    customer_id: str


@router.post("/create")
async def create_referral(payload: ReferralCreateIn):
    res = await generate_referral_code(payload.referrer_customer_id, payload.merchant_id)
    return res


@router.get("/link/{referrer_customer_id}")
async def referral_link(referrer_customer_id: str, merchant_id: str):
    res = await generate_referral_code(referrer_customer_id, merchant_id)
    return {"referral_link": f"https://app.grubrewardhub.com/register?ref={res['referral_code']}", **res}


@router.post("/join")
async def join_via_referral(payload: ReferralRegisterIn):
    referral = await resolve_referral(payload.referral_code, payload.merchant_id)
    if not referral:
        raise HTTPException(status_code=404, detail="referral_not_found")
    if referral.referred_customer_id:
        raise HTTPException(status_code=400, detail="referral_already_redeemed")

    res = await record_referral_join(referral, payload.customer_id)
    return res


@router.get("/balance/{merchant_id}/{customer_id}")
async def referral_balance(merchant_id: str, customer_id: str):
    return await get_points_balance(merchant_id, customer_id)

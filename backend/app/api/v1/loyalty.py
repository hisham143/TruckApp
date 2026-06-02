from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.services.loyalty import award_points, get_points_balance, redeem_reward, list_rewards

router = APIRouter()


class AwardIn(BaseModel):
    merchant_id: str
    customer_id: str
    points: int
    reason: Optional[str] = None


class RedeemIn(BaseModel):
    merchant_id: str
    customer_id: str
    reward_id: str
    staff_id: Optional[str] = None


@router.post("/award")
async def award(payload: AwardIn):
    if payload.points <= 0:
        raise HTTPException(status_code=400, detail="points must be positive")
    res = await award_points(payload.merchant_id, payload.customer_id, payload.points, reason=payload.reason)
    return res


@router.get("/balance/{merchant_id}/{customer_id}")
async def balance(merchant_id: str, customer_id: str):
    res = await get_points_balance(merchant_id, customer_id)
    return res


@router.post("/redeem")
async def redeem(payload: RedeemIn):
    res = await redeem_reward(payload.merchant_id, payload.customer_id, payload.reward_id, staff_id=payload.staff_id)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("reason"))
    return res


@router.get("/rewards/{merchant_id}")
async def rewards(merchant_id: str):
    return await list_rewards(merchant_id)

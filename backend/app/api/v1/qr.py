from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.services.qr import ensure_customer_qr, record_visit_by_qr
from app.services.loyalty import award_points

router = APIRouter()


class ScanIn(BaseModel):
    merchant_id: str
    qr_code: str
    staff_id: Optional[str] = None
    amount: Optional[int] = None


@router.get("/customer/{customer_id}/qr")
async def get_customer_qr(customer_id: str):
    res = await ensure_customer_qr(customer_id)
    if res.get("error"):
        raise HTTPException(status_code=404, detail=res.get("error"))
    return res


@router.post("/scan")
async def scan_qr(payload: ScanIn):
    res = await record_visit_by_qr(payload.merchant_id, payload.qr_code, staff_id=payload.staff_id, amount=payload.amount)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("reason"))

    # award points: example ₹100 => 10 points
    if payload.amount and payload.amount > 0:
        points = int(payload.amount // 10)
        await award_points(payload.merchant_id, res.get("customer_id"), points, reason="purchase", metadata={"amount": payload.amount})

    return res

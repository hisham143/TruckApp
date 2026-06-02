from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.services.onboarding import create_merchant_onboarding

router = APIRouter()


class MerchantOnboardingIn(BaseModel):
    tenant_name: str
    domain: str
    billing_email: str
    merchant_name: str
    slug: str
    owner_email: str
    owner_password: str
    plan_name: str
    plan_price_inr: int
    plan_duration_months: int = 1
    features: Optional[dict] = None


@router.post("/merchant")
async def merchant_onboarding(payload: MerchantOnboardingIn):
    try:
        return await create_merchant_onboarding(
            payload.tenant_name,
            payload.domain,
            payload.billing_email,
            payload.merchant_name,
            payload.slug,
            payload.owner_email,
            payload.owner_password,
            payload.plan_name,
            payload.plan_price_inr,
            payload.plan_duration_months,
            payload.features,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

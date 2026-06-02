import uuid
from sqlalchemy.future import select
from app.db.session import get_session
from app.models import Referral, Customer
from app.services.loyalty import award_points
from typing import Optional, Dict, Any


async def generate_referral_code(referrer_customer_id: str, merchant_id: str) -> Dict[str, str]:
    async with get_session() as session:
        q = await session.execute(
            select(Referral).where(Referral.referrer_customer_id == referrer_customer_id, Referral.merchant_id == merchant_id)
        )
        existing = q.scalars().first()
        if existing:
            return {"referral_code": existing.code}

        code = uuid.uuid4().hex[:10].upper()
        referral = Referral(merchant_id=merchant_id, referrer_customer_id=referrer_customer_id, code=code)
        session.add(referral)
        await session.commit()
        return {"referral_code": code}


async def resolve_referral(referral_code: str, merchant_id: Optional[str] = None) -> Optional[Referral]:
    async with get_session() as session:
        stmt = select(Referral).where(Referral.code == referral_code)
        if merchant_id:
            stmt = stmt.where(Referral.merchant_id == merchant_id)
        q = await session.execute(stmt)
        return q.scalars().first()


async def record_referral_join(referral: Referral, referred_customer_id: str) -> Dict[str, Any]:
    referral.referred_customer_id = referred_customer_id
    async with get_session() as session:
        session.add(referral)
        await session.commit()
    # award points for referrer and new customer
    await award_points(referral.merchant_id, referral.referrer_customer_id, 100, reason="referral_bonus")
    await award_points(referral.merchant_id, referred_customer_id, 50, reason="welcome_bonus")
    return {"referral_id": str(referral.id), "referrer_customer_id": referral.referrer_customer_id, "referred_customer_id": referred_customer_id}

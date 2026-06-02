from typing import Optional, Dict, Any
from sqlalchemy.future import select
from app.db.session import get_session
from app.models import LoyaltyPoint, Reward, RewardRedemption, Customer
from datetime import datetime


def compute_tier(points: int) -> str:
    """Simple tiering logic based on points."""
    if points >= 2000:
        return "Platinum"
    if points >= 1000:
        return "Gold"
    if points >= 500:
        return "Silver"
    return "Bronze"


async def award_points(merchant_id: str, customer_id: str, points: int, reason: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None):
    metadata = metadata or {}
    async with get_session() as session:
        lp = LoyaltyPoint(customer_id=customer_id, merchant_id=merchant_id, points=points, reason=reason or "award", meta=metadata, created_at=datetime.utcnow())
        session.add(lp)
        await session.commit()
        # compute total
        q = await session.execute(select(LoyaltyPoint).where(LoyaltyPoint.customer_id == customer_id, LoyaltyPoint.merchant_id == merchant_id))
        rows = q.scalars().all()
        total = sum([r.points for r in rows])
        return {"customer_id": customer_id, "merchant_id": merchant_id, "points_awarded": points, "total_points": total, "tier": compute_tier(total)}


async def get_points_balance(merchant_id: str, customer_id: str) -> Dict[str, Any]:
    async with get_session() as session:
        q = await session.execute(select(LoyaltyPoint).where(LoyaltyPoint.customer_id == customer_id, LoyaltyPoint.merchant_id == merchant_id))
        rows = q.scalars().all()
        total = sum([r.points for r in rows])
        tier = compute_tier(total)
        return {"customer_id": customer_id, "merchant_id": merchant_id, "total_points": total, "tier": tier}


async def redeem_reward(merchant_id: str, customer_id: str, reward_id: str, staff_id: Optional[str] = None) -> Dict[str, Any]:
    async with get_session() as session:
        # fetch reward
        q = await session.execute(select(Reward).where(Reward.id == reward_id, Reward.merchant_id == merchant_id))
        reward = q.scalars().first()
        if not reward or not reward.available:
            return {"ok": False, "reason": "reward_unavailable"}

        # compute balance
        bal = await get_points_balance(merchant_id, customer_id)
        if bal["total_points"] < reward.points_required:
            return {"ok": False, "reason": "insufficient_points", "required": reward.points_required, "current": bal["total_points"]}

        # create redemption record
        rr = RewardRedemption(reward_id=reward.id, customer_id=customer_id, merchant_id=merchant_id, staff_id=staff_id, status="completed", created_at=datetime.utcnow())
        session.add(rr)

        # deduct points as negative ledger entry
        lp = LoyaltyPoint(customer_id=customer_id, merchant_id=merchant_id, points=-int(reward.points_required), reason=f"redeem:{reward.id}", meta={"reward_title": reward.title}, created_at=datetime.utcnow())
        session.add(lp)

        await session.commit()
        await session.refresh(rr)

        new_bal = await get_points_balance(merchant_id, customer_id)
        return {"ok": True, "redemption_id": str(rr.id), "new_balance": new_bal}


async def list_rewards(merchant_id: str):
    async with get_session() as session:
        q = await session.execute(select(Reward).where(Reward.merchant_id == merchant_id, Reward.available == True))
        rewards = q.scalars().all()
        return [
            {"id": str(r.id), "title": r.title, "points_required": r.points_required, "description": r.description}
            for r in rewards
        ]

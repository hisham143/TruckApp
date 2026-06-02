from typing import Optional, Dict, Any
from sqlalchemy.future import select
from app.db.session import get_session
from app.models import Tenant, Merchant, User, Subscription, SubscriptionPlan
from app.core.security import get_password_hash
from datetime import datetime
from sqlalchemy.exc import NoResultFound


async def get_or_create_plan(name: str, price_inr: int, duration_months: int = 1, features: Optional[Dict[str, Any]] = None) -> SubscriptionPlan:
    features = features or {}
    async with get_session() as session:
        q = await session.execute(select(SubscriptionPlan).where(SubscriptionPlan.name == name))
        plan = q.scalars().first()
        if plan:
            return plan
        plan = SubscriptionPlan(name=name, price_inr=price_inr, duration_months=duration_months, features=features, created_at=datetime.utcnow())
        session.add(plan)
        await session.commit()
        await session.refresh(plan)
        return plan


async def create_merchant_onboarding(
    tenant_name: str,
    domain: str,
    billing_email: str,
    merchant_name: str,
    slug: str,
    owner_email: str,
    owner_password: str,
    plan_name: str,
    plan_price_inr: int,
    plan_duration_months: int,
    features: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    async with get_session() as session:
        tenant = Tenant(name=tenant_name, domain=domain, billing_email=billing_email, created_at=datetime.utcnow())
        session.add(tenant)
        await session.flush()

        merchant = Merchant(tenant_id=tenant.id, name=merchant_name, slug=slug, created_at=datetime.utcnow())
        session.add(merchant)
        await session.flush()

        owner = User(
            tenant_id=tenant.id,
            email=owner_email,
            full_name=owner_email,
            hashed_password=get_password_hash(owner_password),
            role="merchant_owner",
            is_active=True,
            created_at=datetime.utcnow(),
        )
        session.add(owner)
        await session.flush()

        plan = await get_or_create_plan(plan_name, plan_price_inr, plan_duration_months, features=features)
        subscription = Subscription(
            tenant_id=tenant.id,
            plan=plan_name,
            plan_id=plan.id,
            status="pending",
            starts_at=datetime.utcnow(),
            meta={"selected_plan": plan_name},
        )
        session.add(subscription)
        await session.commit()
        await session.refresh(tenant)
        await session.refresh(merchant)
        await session.refresh(owner)
        await session.refresh(subscription)

        return {
            "tenant_id": str(tenant.id),
            "merchant_id": str(merchant.id),
            "owner_id": str(owner.id),
            "subscription_id": str(subscription.id),
            "plan_id": str(plan.id),
            "plan_name": plan.name,
            "plan_price_inr": plan.price_inr,
        }

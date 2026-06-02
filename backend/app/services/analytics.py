from datetime import datetime, timedelta
from typing import Any, Dict, List
from sqlalchemy.future import select
from sqlalchemy import func, Integer
from app.db.session import get_session
from app.models import Customer, Visit, Transaction, RewardRedemption, LoyaltyPoint, Merchant, Subscription, Notification


async def merchant_analytics(merchant_id: str) -> Dict[str, Any]:
    now = datetime.utcnow()
    recent_cutoff = now - timedelta(days=30)
    async with get_session() as session:
        total_customers = (await session.execute(select(func.count()).select_from(Customer).where(Customer.merchant_id == merchant_id))).scalar_one()
        active_customers = (await session.execute(
            select(func.count(func.distinct(Visit.customer_id))).where(Visit.merchant_id == merchant_id, Visit.created_at >= recent_cutoff)
        )).scalar_one()
        returning_customers = (await session.execute(
            select(func.count()).select_from(
                select(Visit.customer_id, func.count().label("visit_count")).where(Visit.merchant_id == merchant_id).group_by(Visit.customer_id).having(func.count() > 1).subquery()
            )
        )).scalar_one()
        total_visits = (await session.execute(select(func.count()).select_from(Visit).where(Visit.merchant_id == merchant_id))).scalar_one()
        revenue_generated = (await session.execute(select(func.coalesce(func.sum(Transaction.amount), 0)).where(Transaction.merchant_id == merchant_id))).scalar_one()
        total_redemptions = (await session.execute(select(func.count()).select_from(RewardRedemption).where(RewardRedemption.merchant_id == merchant_id))).scalar_one()
        loyalty_participants = (await session.execute(
            select(func.count(func.distinct(LoyaltyPoint.customer_id))).where(LoyaltyPoint.merchant_id == merchant_id)
        )).scalar_one()
        participation_rate = float(loyalty_participants) / total_customers * 100 if total_customers else 0.0
        redemption_rate = float(total_redemptions) / total_customers * 100 if total_customers else 0.0
        campaign_stats = (await session.execute(
            select(Notification.channel, func.count().label("count"), func.sum(func.cast(Notification.delivered, Integer)).label("delivered"))
            .where(Notification.merchant_id == merchant_id)
            .group_by(Notification.channel)
        )).all()
        campaign_performance = [{"channel": row[0], "sent": row[1], "delivered": int(row[2] or 0)} for row in campaign_stats]

        return {
            "merchant_id": merchant_id,
            "total_customers": total_customers,
            "active_customers": active_customers,
            "returning_customers": returning_customers,
            "total_visits": total_visits,
            "revenue_generated": revenue_generated,
            "reward_redemptions": total_redemptions,
            "loyalty_participation_rate": round(participation_rate, 2),
            "reward_redemption_rate": round(redemption_rate, 2),
            "campaign_performance": campaign_performance,
        }


async def platform_analytics() -> Dict[str, Any]:
    now = datetime.utcnow()
    month_cutoff = now - timedelta(days=30)
    async with get_session() as session:
        total_customers = (await session.execute(select(func.count()).select_from(Customer))).scalar_one()
        active_merchants = (await session.execute(select(func.count()).select_from(Merchant).where(Merchant.is_active == True))).scalar_one()
        total_revenue = (await session.execute(select(func.coalesce(func.sum(Transaction.amount), 0)))).scalar_one()
        subscription_growth = (await session.execute(select(func.count()).select_from(Subscription).where(Subscription.starts_at >= month_cutoff))).scalar_one()
        churned_merchants = (await session.execute(
            select(func.count()).select_from(Merchant).where(
                Merchant.is_active == False,
                Merchant.created_at < month_cutoff,
            )
        )).scalar_one()
        top_merchants_query = await session.execute(
            select(Merchant.id, Merchant.name, func.coalesce(func.sum(Transaction.amount), 0).label("revenue"))
            .join(Transaction, Transaction.merchant_id == Merchant.id)
            .group_by(Merchant.id)
            .order_by(func.sum(Transaction.amount).desc())
            .limit(5)
        )
        top_merchants = [
            {"merchant_id": str(row[0]), "merchant_name": row[1], "revenue": row[2]} for row in top_merchants_query.all()
        ]
        return {
            "total_customers": total_customers,
            "active_merchants": active_merchants,
            "platform_revenue": total_revenue,
            "subscription_growth_last_30d": subscription_growth,
            "merchant_churn": churned_merchants,
            "top_performing_merchants": top_merchants,
        }

import uuid
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    UniqueConstraint,
    Index,
    JSON,
    UUID,
)
from sqlalchemy.orm import relationship
from app.db.base import Base


def gen_uuid():
    return str(uuid.uuid4())


class Tenant(Base):
    __tablename__ = "tenants"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    name = Column(String(255), nullable=False)
    domain = Column(String(255), nullable=True, unique=True)
    billing_email = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True, index=True)

    subscriptions = relationship("Subscription", back_populates="tenant")
    users = relationship("User", back_populates="tenant")
    merchants = relationship("Merchant", back_populates="tenant")


class Subscription(Base):
    __tablename__ = "subscriptions"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    tenant_id = Column(UUID(as_uuid=False), ForeignKey("tenants.id"), nullable=False, index=True)
    plan = Column(String(100), nullable=False)
    plan_id = Column(UUID(as_uuid=False), ForeignKey("subscription_plans.id"), nullable=True, index=True)
    status = Column(String(50), nullable=False, default="active")
    starts_at = Column(DateTime, default=datetime.utcnow)
    ends_at = Column(DateTime, nullable=True)
    meta = Column("metadata", JSON, default={})

    tenant = relationship("Tenant", back_populates="subscriptions")
    plan_obj = relationship("SubscriptionPlan")


class User(Base):
    __tablename__ = "users"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    tenant_id = Column(UUID(as_uuid=False), ForeignKey("tenants.id"), nullable=True, index=True)
    email = Column(String(255), nullable=False, index=True)
    phone = Column(String(32), nullable=True)
    full_name = Column(String(255), nullable=True)
    hashed_password = Column(String(512), nullable=True)
    role = Column(String(50), nullable=False, default="customer")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    tenant = relationship("Tenant", back_populates="users")

    __table_args__ = (
        UniqueConstraint("tenant_id", "email", name="uq_user_tenant_email"),
    )


class Merchant(Base):
    __tablename__ = "merchants"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    tenant_id = Column(UUID(as_uuid=False), ForeignKey("tenants.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    slug = Column(String(255), nullable=False, index=True)
    logo_url = Column(String(1024), nullable=True)
    config = Column(JSON, default={})
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    tenant = relationship("Tenant", back_populates="merchants")


class Staff(Base):
    __tablename__ = "staff"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    merchant_id = Column(UUID(as_uuid=False), ForeignKey("merchants.id"), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False, index=True)
    role = Column(String(50), default="staff")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")
    merchant = relationship("Merchant")


class Customer(Base):
    __tablename__ = "customers"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    merchant_id = Column(UUID(as_uuid=False), ForeignKey("merchants.id"), nullable=False, index=True)
    customer_code = Column(String(64), nullable=False, unique=True, index=True)
    qr_code = Column(String(128), nullable=True, unique=True, index=True)
    full_name = Column(String(255), nullable=True)
    phone = Column(String(32), nullable=True, index=True)
    email = Column(String(255), nullable=True)
    birthday = Column(DateTime, nullable=True)
    gender = Column(String(32), nullable=True)
    meta = Column("metadata", JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)

    merchant = relationship("Merchant")


class CustomerProfile(Base):
    __tablename__ = "customer_profiles"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    customer_id = Column(UUID(as_uuid=False), ForeignKey("customers.id"), nullable=False, index=True)
    preferred_food_category = Column(String(255), nullable=True)
    extra = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)

    customer = relationship("Customer")


class Visit(Base):
    __tablename__ = "visits"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    merchant_id = Column(UUID(as_uuid=False), ForeignKey("merchants.id"), nullable=False, index=True)
    customer_id = Column(UUID(as_uuid=False), ForeignKey("customers.id"), nullable=True, index=True)
    staff_id = Column(UUID(as_uuid=False), ForeignKey("staff.id"), nullable=True)
    qr_code_id = Column(String(128), nullable=True, index=True)
    amount = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    customer = relationship("Customer")
    merchant = relationship("Merchant")


class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    visit_id = Column(UUID(as_uuid=False), ForeignKey("visits.id"), nullable=True, index=True)
    merchant_id = Column(UUID(as_uuid=False), ForeignKey("merchants.id"), nullable=False, index=True)
    amount = Column(Integer, nullable=False)
    currency = Column(String(8), default="INR")
    meta = Column("metadata", JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)

    visit = relationship("Visit")


class LoyaltyPoint(Base):
    __tablename__ = "loyalty_points"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    customer_id = Column(UUID(as_uuid=False), ForeignKey("customers.id"), nullable=False, index=True)
    merchant_id = Column(UUID(as_uuid=False), ForeignKey("merchants.id"), nullable=False, index=True)
    points = Column(Integer, nullable=False)
    reason = Column(String(255), nullable=True)
    meta = Column("metadata", JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    customer = relationship("Customer")


class Reward(Base):
    __tablename__ = "rewards"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    merchant_id = Column(UUID(as_uuid=False), ForeignKey("merchants.id"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    points_required = Column(Integer, nullable=False)
    available = Column(Boolean, default=True)
    meta = Column("metadata", JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)

    merchant = relationship("Merchant")


class SubscriptionPlan(Base):
    __tablename__ = "subscription_plans"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    name = Column(String(100), nullable=False)
    price_inr = Column(Integer, nullable=False)
    duration_months = Column(Integer, nullable=False, default=1)
    features = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)


class RewardRedemption(Base):
    __tablename__ = "reward_redemptions"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    reward_id = Column(UUID(as_uuid=False), ForeignKey("rewards.id"), nullable=False, index=True)
    customer_id = Column(UUID(as_uuid=False), ForeignKey("customers.id"), nullable=False, index=True)
    merchant_id = Column(UUID(as_uuid=False), ForeignKey("merchants.id"), nullable=False, index=True)
    staff_id = Column(UUID(as_uuid=False), ForeignKey("staff.id"), nullable=True)
    status = Column(String(50), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)

    reward = relationship("Reward")


class Campaign(Base):
    __tablename__ = "campaigns"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    merchant_id = Column(UUID(as_uuid=False), ForeignKey("merchants.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    type = Column(String(50), nullable=False)
    payload = Column(JSON, default={})
    starts_at = Column(DateTime, nullable=True)
    ends_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    merchant = relationship("Merchant")


class Referral(Base):
    __tablename__ = "referrals"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    merchant_id = Column(UUID(as_uuid=False), ForeignKey("merchants.id"), nullable=False, index=True)
    referrer_customer_id = Column(UUID(as_uuid=False), ForeignKey("customers.id"), nullable=False, index=True)
    referred_customer_id = Column(UUID(as_uuid=False), ForeignKey("customers.id"), nullable=True, index=True)
    code = Column(String(128), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    merchant = relationship("Merchant")


class Notification(Base):
    __tablename__ = "notifications"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    merchant_id = Column(UUID(as_uuid=False), ForeignKey("merchants.id"), nullable=True, index=True)
    customer_id = Column(UUID(as_uuid=False), ForeignKey("customers.id"), nullable=True, index=True)
    channel = Column(String(50), nullable=False)
    payload = Column(JSON, default={})
    delivered = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    actor_id = Column(UUID(as_uuid=False), nullable=True, index=True)
    actor_type = Column(String(50), nullable=True)
    action = Column(String(255), nullable=False)
    object_type = Column(String(100), nullable=True)
    object_id = Column(String(255), nullable=True)
    meta = Column("metadata", JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


# Indexes for common queries
Index("ix_loyalty_customer_merchant", LoyaltyPoint.customer_id, LoyaltyPoint.merchant_id)
Index("ix_visits_merchant_created", Visit.merchant_id, Visit.created_at)

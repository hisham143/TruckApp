from datetime import timedelta, datetime
import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr

from app.core.security import verify_password, get_password_hash, create_access_token
from app.db.session import get_session
from sqlalchemy.future import select
from app.models import User, Tenant, Customer
from app.services.referral import resolve_referral, record_referral_join
from app.services.loyalty import award_points

router = APIRouter()


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginIn(BaseModel):
    email: EmailStr
    password: str


@router.post("/login", response_model=Token)
async def login(payload: LoginIn):
    async with get_session() as session:
        q = await session.execute(select(User).where(User.email == payload.email))
        user = q.scalars().first()
        if not user or not user.hashed_password:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

        if not verify_password(payload.password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

        tenant_id = user.tenant_id or ""
        access_token = create_access_token(subject=str(user.id), tenant_id=str(tenant_id), role=user.role, expires_delta=timedelta(hours=8))

        return {"access_token": access_token, "token_type": "bearer"}


class RegisterIn(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    merchant_id: Optional[str] = None
    referral_code: Optional[str] = None


def make_customer_code() -> str:
    return f"CUST-{uuid.uuid4().hex[:8].upper()}"


@router.post("/register", response_model=Token)
async def register(payload: RegisterIn):
    async with get_session() as session:
        user = User(
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=get_password_hash(payload.password),
            role="customer",
            is_active=True,
            created_at=datetime.utcnow(),
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

        customer_id = None
        if payload.merchant_id:
            customer = Customer(
                merchant_id=payload.merchant_id,
                customer_code=make_customer_code(),
                full_name=payload.full_name,
                email=payload.email,
                created_at=datetime.utcnow(),
            )
            session.add(customer)
            await session.commit()
            await session.refresh(customer)
            customer_id = str(customer.id)
            if payload.referral_code:
                referral = await resolve_referral(payload.referral_code, payload.merchant_id)
                if referral:
                    await record_referral_join(referral, customer_id)
            # new customer welcome points if no referral
            if not payload.referral_code:
                await award_points(payload.merchant_id, customer_id, 25, reason="welcome_bonus")

        token = create_access_token(subject=str(user.id), tenant_id=str(user.tenant_id or ""), role=user.role, expires_delta=timedelta(hours=24))
        return {"access_token": token, "token_type": "bearer", "customer_id": customer_id}

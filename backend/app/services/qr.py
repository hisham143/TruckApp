import io
import base64
import uuid
from typing import Optional
import qrcode
from sqlalchemy.future import select
from app.db.session import get_session
from app.models import Customer, Visit, Transaction
from datetime import datetime


async def ensure_customer_qr(customer_id: str) -> dict:
    """Ensure customer has a QR code; return data URL and code."""
    async with get_session() as session:
        q = await session.execute(select(Customer).where(Customer.id == customer_id))
        customer = q.scalars().first()
        if not customer:
            return {"error": "customer_not_found"}

        if not customer.qr_code:
            customer.qr_code = str(uuid.uuid4())
            session.add(customer)
            await session.commit()
            await session.refresh(customer)

        # generate image
        img = qrcode.make(customer.qr_code)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode('ascii')
        data_url = f"data:image/png;base64,{b64}"
        return {"qr_code": customer.qr_code, "data_url": data_url}


async def record_visit_by_qr(merchant_id: str, qr_code: str, staff_id: Optional[str] = None, amount: Optional[int] = None):
    async with get_session() as session:
        q = await session.execute(select(Customer).where(Customer.qr_code == qr_code, Customer.merchant_id == merchant_id))
        customer = q.scalars().first()
        if not customer:
            return {"ok": False, "reason": "customer_not_found"}

        visit = Visit(merchant_id=merchant_id, customer_id=customer.id, staff_id=staff_id, qr_code_id=qr_code, amount=amount, created_at=datetime.utcnow())
        session.add(visit)
        await session.commit()
        await session.refresh(visit)

        txn = None
        if amount:
            txn = Transaction(visit_id=visit.id, merchant_id=merchant_id, amount=amount, currency="INR", meta={}, created_at=datetime.utcnow())
            session.add(txn)
            await session.commit()
            await session.refresh(txn)

        return {"ok": True, "visit_id": str(visit.id), "transaction_id": str(txn.id) if txn else None, "customer_id": str(customer.id)}

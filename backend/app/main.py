from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import status, auth, billing, loyalty, qr, referral, onboarding, notifications, analytics

app = FastAPI(title="Grub Reward Hub API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(status.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(onboarding.router, prefix="/api/v1/onboarding", tags=["onboarding"])
app.include_router(billing.router, prefix="/api/v1/billing", tags=["billing"])
app.include_router(loyalty.router, prefix="/api/v1/loyalty", tags=["loyalty"])
app.include_router(qr.router, prefix="/api/v1/qr", tags=["qr"])
app.include_router(referral.router, prefix="/api/v1/referral", tags=["referral"])
app.include_router(notifications.router, prefix="/api/v1/notifications", tags=["notifications"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["analytics"])

@app.on_event("startup")
async def on_startup():
    from app.db.session import engine
    from app.db.base import Base
    import app.models  # noqa
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


from fastapi import APIRouter, HTTPException, Depends
from app.services.analytics import merchant_analytics, platform_analytics
from app.api.deps import require_role

router = APIRouter()


@router.get("/merchant/{merchant_id}")
async def get_merchant_analytics(merchant_id: str):
    try:
        return await merchant_analytics(merchant_id)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/platform")
async def get_platform_analytics(current_user=Depends(require_role("super_admin"))):
    try:
        return await platform_analytics()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


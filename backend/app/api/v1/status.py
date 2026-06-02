from fastapi import APIRouter

router = APIRouter()


@router.get("/status")
async def get_status():
    return {"service": "grub-reward-hub", "version": "v0.1.0"}

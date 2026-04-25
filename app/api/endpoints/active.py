from fastapi import APIRouter, Depends
from app.services.session_service import get_active_sessions
from app.dependencies.db import get_redis

router = APIRouter()

@router.get("/ips")
async def get_active_ips(redis=Depends(get_redis)):
    sessions = await get_active_sessions(redis)
    return sessions
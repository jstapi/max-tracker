from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.stats_service import get_online_count, get_user_history, get_cta_summary
from app.dependencies.db import get_db, get_redis


router = APIRouter()

def parse_datetime_param(value: Optional[str]) -> Optional[datetime]:
    if value is None:
        return None
    try:
        return datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError:
        raise HTTPException(status_code=422, detail=f"Invalid datetime format: {value}")

@router.get("/online-count")
async def online_count(redis=Depends(get_redis)):
    count = await get_online_count(redis)
    return {"online_count": count}

@router.get("/user-history/{ip}")
async def user_history(ip: str, db: AsyncSession = Depends(get_db)):
    return await get_user_history(db, ip)

@router.get("/cta-summary")
async def cta_summary(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    return await get_cta_summary(db, parse_datetime_param(start_date), parse_datetime_param(end_date))
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.stats import VisitStatsFilter, CTAStatsFilter
from app.services.stats_service import get_visits_stats, get_cta_events_stats
from app.dependencies.db import get_db

router = APIRouter()

def parse_datetime_param(value: Optional[str]) -> Optional[datetime]:
    if value is None:
        return None
    try:
        # ISO format: 2024-01-01T00:00:00 or 2024-01-01
        return datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError:
        raise HTTPException(status_code=422, detail=f"Invalid datetime format: {value}")

@router.get("/visits")
async def visits_stats(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    ip: Optional[str] = Query(None),
    sort_by: str = "start_time",
    order: str = "desc",
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    filters = VisitStatsFilter(
        start_date=parse_datetime_param(start_date),
        end_date=parse_datetime_param(end_date),
        ip=ip,
        sort_by=sort_by,
        order=order,
        limit=limit,
        offset=offset
    )
    return await get_visits_stats(db, filters)

@router.get("/cta")
async def cta_stats(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    event_type: Optional[str] = Query(None),
    ip: Optional[str] = Query(None),
    sort_by: str = "created_at",
    order: str = "desc",
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    filters = CTAStatsFilter(
        start_date=parse_datetime_param(start_date),
        end_date=parse_datetime_param(end_date),
        event_type=event_type,
        ip=ip,
        sort_by=sort_by,
        order=order,
        limit=limit,
        offset=offset
    )
    return await get_cta_events_stats(db, filters)
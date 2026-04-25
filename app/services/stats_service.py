from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from app.models.session import Session
from app.models.cta_event import CTAEvent
from app.schemas.stats import VisitStatsFilter, CTAStatsFilter
from datetime import datetime
from uuid import UUID

async def get_visits_stats(db: AsyncSession, filters: VisitStatsFilter):
    query = select(Session).where(Session.end_time.isnot(None))
    if filters.start_date:
        query = query.where(Session.start_time >= filters.start_date)
    if filters.end_date:
        query = query.where(Session.start_time <= filters.end_date)
    if filters.ip:
        query = query.where(Session.ip == filters.ip)

    order_col = getattr(Session, filters.sort_by, Session.start_time)
    if filters.order == "desc":
        query = query.order_by(order_col.desc())
    else:
        query = query.order_by(order_col.asc())

    query = query.offset(filters.offset).limit(filters.limit)
    result = await db.execute(query)
    return result.scalars().all()

async def get_cta_events_stats(db: AsyncSession, filters: CTAStatsFilter):
    query = select(CTAEvent).join(Session, CTAEvent.session_id == Session.id)
    if filters.start_date:
        query = query.where(CTAEvent.created_at >= filters.start_date)
    if filters.end_date:
        query = query.where(CTAEvent.created_at <= filters.end_date)
    if filters.event_type:
        query = query.where(CTAEvent.event_type == filters.event_type)
    if filters.ip:
        query = query.where(Session.ip == filters.ip)

    order_col = getattr(CTAEvent, filters.sort_by, CTAEvent.created_at)
    if filters.order == "desc":
        query = query.order_by(order_col.desc())
    else:
        query = query.order_by(order_col.asc())

    query = query.offset(filters.offset).limit(filters.limit)
    result = await db.execute(query)
    return result.scalars().all()

async def get_online_count(redis_client) -> int:
    return await redis_client.scard("active_ips")

async def get_user_history(db: AsyncSession, ip: str):
    # Get all sessions for IP
    sessions_result = await db.execute(select(Session).where(Session.ip == ip).order_by(Session.start_time))
    sessions = sessions_result.scalars().all()
    session_ids = [s.id for s in sessions]
    # Get all CTA events for those sessions
    cta_result = await db.execute(select(CTAEvent).where(CTAEvent.session_id.in_(session_ids)).order_by(CTAEvent.created_at))
    cta_events = cta_result.scalars().all()
    return {"ip": ip, "sessions": sessions, "cta_events": cta_events}

async def get_cta_summary(db: AsyncSession, start_date: Optional[datetime], end_date: Optional[datetime]) -> dict:
    query = select(CTAEvent.event_type, func.count(CTAEvent.id)).group_by(CTAEvent.event_type)
    if start_date:
        query = query.where(CTAEvent.created_at >= start_date)
    if end_date:
        query = query.where(CTAEvent.created_at <= end_date)
    result = await db.execute(query)
    return dict(result.all())
import uuid
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func

from app.models.session import Session
from app.redis_client import redis_client
from app.config import settings


async def create_session(
    db: AsyncSession,
    ip: str,
    user_agent: Optional[str],
    referer: Optional[str]
) -> uuid.UUID:
    """
    Create a new session in database and register it in Redis.
    Returns the session UUID.
    """
    # 1. Insert into PostgreSQL
    new_session = Session(ip=ip, user_agent=user_agent, referer=referer)
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)

    session_id = new_session.id
    now_ts = datetime.now(timezone.utc).timestamp()

    # 2. Store in Redis
    async with redis_client.pipeline() as pipe:
        # session key -> IP (for quick lookup)
        await pipe.setex(
            f"session:{session_id}",
            settings.SESSION_TIMEOUT_SECONDS,
            ip
        )
        # sorted set of active sessions, score = start_time (timestamp)
        await pipe.zadd(
            "active_sessions",
            {str(session_id): now_ts}
        )
        # set of active IPs
        await pipe.sadd("active_ips", ip)
        # set TTL for the sorted set? No, we rely on session keys having TTL.
        await pipe.execute()

    return session_id


async def end_session(db: AsyncSession, session_id: uuid.UUID) -> bool:
    """
    Mark session as finished in database and clean up Redis records.
    Returns True if session was found and ended, False otherwise.
    """
    # 1. Find the session in DB that is still active
    stmt = select(Session).where(
        Session.id == session_id,
        Session.end_time.is_(None)
    )
    result = await db.execute(stmt)
    session = result.scalar_one_or_none()
    if not session:
        return False

    # 2. Update end_time in DB
    session.end_time = datetime.now(timezone.utc)
    await db.commit()

    # 3. Clean Redis
    async with redis_client.pipeline() as pipe:
        await pipe.delete(f"session:{session_id}")
        await pipe.zrem("active_sessions", str(session_id))
        # Check if any other active sessions exist for the same IP
        other_active = await _has_other_active_sessions(db, session.ip, session_id)
        if not other_active:
            await pipe.srem("active_ips", session.ip)
        await pipe.execute()

    return True


async def get_active_sessions(redis_client) -> List[Dict[str, Any]]:
    """
    Retrieve all currently active sessions from Redis.
    Returns list of dicts with keys: session_id, ip, start_time_utc.
    """
    # Get all session IDs with their scores (start_time)
    active = await redis_client.zrange(
        "active_sessions", 0, -1, withscores=True
    )
    if not active:
        return []

    sessions = []
    for member, score in active:
        session_id_str = member
        # Get IP from session key
        ip = await redis_client.get(f"session:{session_id_str}")
        if ip is None:
            # Stale entry (TTL expired but still in sorted set) – remove it
            await redis_client.zrem("active_sessions", session_id_str)
            continue
        sessions.append({
            "session_id": session_id_str,
            "ip": ip,
            "start_time_utc": datetime.fromtimestamp(score, tz=timezone.utc).isoformat()
        })
    return sessions


async def _has_other_active_sessions(
    db: AsyncSession,
    ip: str,
    exclude_session_id: uuid.UUID
) -> bool:
    """
    Check if there is any other active session (end_time IS NULL)
    for the given IP, excluding the provided session_id.
    """
    stmt = select(func.count()).select_from(Session).where(
        Session.ip == ip,
        Session.end_time.is_(None),
        Session.id != exclude_session_id
    )
    result = await db.execute(stmt)
    count = result.scalar_one()
    return count > 0
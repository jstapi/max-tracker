import asyncio
from datetime import datetime, timedelta
from sqlalchemy import select, update
from app.database import async_session
from app.models.session import Session
from app.redis_client import redis_client
from app.config import settings

cleanup_task = None

async def cleanup_expired_sessions():
    timeout_ago = datetime.utcnow() - timedelta(seconds=settings.SESSION_TIMEOUT_SECONDS)
    async with async_session() as db:
        # Find sessions without end_time older than timeout
        stmt = select(Session).where(
            Session.end_time.is_(None),
            Session.start_time <= timeout_ago
        )
        result = await db.execute(stmt)
        expired = result.scalars().all()

        for session in expired:
            session.end_time = session.start_time + timedelta(seconds=settings.SESSION_TIMEOUT_SECONDS)
            await redis_client.delete(f"session:{session.id}")
            await redis_client.srem("active_ips", session.ip)

        await db.commit()

async def _cleanup_loop(interval: int):
    while True:
        try:
            await cleanup_expired_sessions()
        except Exception as e:
            print(f"Cleanup error: {e}")
        await asyncio.sleep(interval)

async def start_cleanup_task():
    global cleanup_task
    loop = asyncio.get_event_loop()
    cleanup_task = loop.create_task(_cleanup_loop(settings.CLEANUP_INTERVAL_SECONDS))
    return cleanup_task

async def stop_cleanup_task(task):
    if task:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
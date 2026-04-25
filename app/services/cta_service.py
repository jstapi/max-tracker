from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.models.cta_event import CTAEvent
from app.models.session import Session
from sqlalchemy import select

async def log_cta_event(db: AsyncSession, session_id: UUID, event_type: str, event_data: dict | None) -> CTAEvent:
    # Verify session exists
    stmt = select(Session).where(Session.id == session_id)
    result = await db.execute(stmt)
    session = result.scalar_one_or_none()
    if not session:
        raise ValueError(f"Session {session_id} not found")

    event = CTAEvent(session_id=session_id, event_type=event_type, event_data=event_data)
    db.add(event)
    await db.commit()
    await db.refresh(event)
    return event
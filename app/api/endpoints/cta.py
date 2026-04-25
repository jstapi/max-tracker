from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.cta import CTAClickRequest
from app.services.cta_service import log_cta_event
from app.dependencies.db import get_db

router = APIRouter()

@router.post("/click")
async def cta_click(
    req: CTAClickRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        event = await log_cta_event(db, req.session_id, req.event_type, req.event_data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"event_id": event.id, "status": "logged"}
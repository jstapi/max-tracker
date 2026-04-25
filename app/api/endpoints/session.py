from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.session import SessionStartRequest, SessionStartResponse, SessionEndRequest
from app.services.session_service import create_session, end_session
from app.dependencies.db import get_db

router = APIRouter()

@router.post("/start", response_model=SessionStartResponse)
async def start_session(
    req: SessionStartRequest,
    db: AsyncSession = Depends(get_db)
):
    session_id = await create_session(db, req.ip, req.user_agent, req.referer)
    return SessionStartResponse(session_id=session_id)

@router.post("/end")
async def end_session_route(
    req: SessionEndRequest,
    db: AsyncSession = Depends(get_db)
):
    success = await end_session(db, req.session_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found or already ended")
    return {"status": "ended"}
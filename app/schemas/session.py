from pydantic import BaseModel
from uuid import UUID

class SessionStartRequest(BaseModel):
    ip: str
    user_agent: str | None = None
    referer: str | None = None

class SessionStartResponse(BaseModel):
    session_id: UUID

class SessionEndRequest(BaseModel):
    session_id: UUID
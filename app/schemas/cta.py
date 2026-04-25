from pydantic import BaseModel
from uuid import UUID
from typing import Any

class CTAClickRequest(BaseModel):
    session_id: UUID
    event_type: str
    event_data: dict[str, Any] | None = None
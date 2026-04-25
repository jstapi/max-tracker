from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class VisitStatsFilter(BaseModel):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    ip: Optional[str] = None
    sort_by: str = "start_time"      # start_time, end_time, duration
    order: str = "desc"
    limit: int = 100
    offset: int = 0

class CTAStatsFilter(BaseModel):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    event_type: Optional[str] = None
    ip: Optional[str] = None
    sort_by: str = "created_at"
    order: str = "desc"
    limit: int = 100
    offset: int = 0
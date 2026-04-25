import uuid
from sqlalchemy import Column, String, DateTime, Text, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.database import Base

class Session(Base):
    __tablename__ = "sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ip = Column(String(45), nullable=False)
    user_agent = Column(Text, nullable=True)
    referer = Column(Text, nullable=True)
    start_time = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    end_time = Column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("ix_sessions_ip", "ip"),
        Index("ix_sessions_start_time", "start_time"),
    )
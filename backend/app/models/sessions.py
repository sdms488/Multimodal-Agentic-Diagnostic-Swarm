from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, String, ForeignKey, UniqueConstraint

from app.models.base import Base


class AuthSession(Base):
    __tablename__ = "auth_sessions"

    id = Column(String(256), primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    machine_id = Column(String(128), ForeignKey("machines.id"), nullable=True, index=True)
    token = Column(String(512), nullable=False, unique=True, index=True)
    expires_at = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

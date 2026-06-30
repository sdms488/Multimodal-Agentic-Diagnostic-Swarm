from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import Base


class Upload(Base):
    __tablename__ = "uploads"

    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(String(128), ForeignKey("machines.id"), nullable=False, index=True)
    filename = Column(String(512), nullable=False, index=True)
    original_path = Column(String(1024), nullable=True)
    mime_type = Column(String(128), nullable=True)
    size_bytes = Column(Integer, nullable=True)
    category = Column(String(64), nullable=False, default="manual", index=True)
    chunk_count = Column(Integer, nullable=False, default=0)
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    machine = relationship("Machine", back_populates="uploads")

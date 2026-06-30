from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, String, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import Base


class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"

    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(String(128), ForeignKey("machines.id"), nullable=False, index=True)
    maintenance_type = Column(String(64), nullable=False, index=True)
    priority = Column(String(32), nullable=False, index=True)
    status = Column(String(32), nullable=False, default="Scheduled", index=True)
    description = Column(Text, nullable=True)
    repair_steps = Column(JSON, nullable=True)
    spare_parts = Column(JSON, nullable=True)
    estimated_downtime = Column(String(64), nullable=True)
    scheduled_date = Column(String(32), nullable=True)
    completed_date = Column(String(32), nullable=True)
    assigned_technician = Column(String(128), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    machine = relationship("Machine", back_populates="maintenance_records")

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, Float, Integer, String, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import Base


class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(String(128), ForeignKey("machines.id"), nullable=True, index=True)
    query = Column(Text, nullable=False)
    diagnosis = Column(Text, nullable=False)
    severity = Column(String(64), nullable=False, index=True)
    confidence = Column(Float, nullable=False)
    evidence = Column(JSON, nullable=True)
    agent_votes = Column(JSON, nullable=True)
    status = Column(String(32), nullable=False, default="completed", index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    machine = relationship("Machine", back_populates="diagnoses")
    events = relationship("DiagnosisEvent", back_populates="diagnosis")


class DiagnosisEvent(Base):
    __tablename__ = "diagnosis_events"

    id = Column(Integer, primary_key=True, index=True)
    diagnosis_id = Column(Integer, ForeignKey("diagnoses.id"), nullable=False, index=True)
    agent_name = Column(String(128), nullable=False, index=True)
    result = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    diagnosis = relationship("Diagnosis", back_populates="events")

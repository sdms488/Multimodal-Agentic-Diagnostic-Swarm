from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, Float, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import Base


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(256), nullable=False, unique=True, index=True)
    industry = Column(String(128), nullable=True, index=True)
    location = Column(String(256), nullable=True, index=True)
    contact_email = Column(String(256), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    machines = relationship("Machine", back_populates="company")


class Machine(Base):
    __tablename__ = "machines"

    id = Column(String(128), primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True, index=True)
    name = Column(String(256), nullable=False, index=True)
    equipment_type = Column(String(128), nullable=True, index=True)
    manufacturer = Column(String(128), nullable=True)
    model = Column(String(128), nullable=True)
    serial_number = Column(String(128), nullable=True, index=True)
    location = Column(String(256), nullable=True)
    operating_conditions = Column(Text, nullable=True)
    status = Column(String(32), nullable=False, default="active", index=True)
    health_score = Column(Float, nullable=True)
    failure_probability = Column(Float, nullable=True)
    rul = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    company = relationship("Company", back_populates="machines")
    uploads = relationship("Upload", back_populates="machine")
    diagnoses = relationship("Diagnosis", back_populates="machine")
    maintenance_records = relationship(
        "MaintenanceRecord", back_populates="machine", lazy="dynamic"
    )

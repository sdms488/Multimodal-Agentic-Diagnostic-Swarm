from app.models.base import Base, get_db, init_db, seed_if_empty, Session, engine
from app.models.machines import Company, Machine
from app.models.uploads import Upload
from app.models.users import User
from app.models.diagnoses import Diagnosis, DiagnosisEvent
from app.models.maintenance import MaintenanceRecord
from app.models.reports import Report

DiagnosisHistory = DiagnosisEvent

__all__ = [
    "Base",
    "get_db",
    "init_db",
    "seed_if_empty",
    "Session",
    "engine",
    "Company",
    "Machine",
    "Upload",
    "User",
    "Diagnosis",
    "DiagnosisHistory",
    "MaintenanceRecord",
    "Report",
]

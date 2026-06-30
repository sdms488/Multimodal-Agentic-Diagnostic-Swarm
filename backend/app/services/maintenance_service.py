import logging
from typing import List, Optional
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from app.models.database import Session, MaintenanceRecord

logger = logging.getLogger(__name__)


def create_maintenance_record(data: dict) -> Optional[MaintenanceRecord]:
    db = Session()
    try:
        record = MaintenanceRecord(**data)
        db.add(record)
        db.commit()
        db.refresh(record)
        return record
    except IntegrityError:
        db.rollback()
        logger.exception("Failed to create maintenance record")
        return None
    finally:
        db.close()


def get_maintenance_records(
    machine_id: str,
    limit: int = 50,
) -> List[dict]:
    db = Session()
    try:
        records = (
            db.query(MaintenanceRecord)
            .filter(MaintenanceRecord.machine_id == machine_id)
            .order_by(MaintenanceRecord.created_at.desc())
            .limit(limit)
            .all()
        )
        return [_record_to_dict(r) for r in records]
    finally:
        db.close()


def update_maintenance_status(record_id: int, status: str) -> bool:
    db = Session()
    try:
        record = db.query(MaintenanceRecord).filter(MaintenanceRecord.id == record_id).first()
        if not record:
            return False
        record.status = status
        if status == "completed":
            record.completed_date = datetime.utcnow().isoformat()
        db.commit()
        return True
    except Exception:
        db.rollback()
        return False
    finally:
        db.close()


def _record_to_dict(r: MaintenanceRecord) -> dict:
    return {
        "id": r.id,
        "machine_id": r.machine_id,
        "maintenance_type": r.maintenance_type,
        "priority": r.priority,
        "status": r.status,
        "description": r.description,
        "repair_steps": r.repair_steps or [],
        "spare_parts": r.spare_parts or [],
        "estimated_downtime": r.estimated_downtime,
        "scheduled_date": r.scheduled_date,
        "completed_date": r.completed_date,
        "assigned_technician": r.assigned_technician,
        "created_at": r.created_at.isoformat() if r.created_at else None,
        "updated_at": r.updated_at.isoformat() if r.updated_at else None,
    }


def seed_if_empty():
    db = Session()
    try:
        if db.query(MaintenanceRecord).count() == 0:
            pass
    finally:
        db.close()

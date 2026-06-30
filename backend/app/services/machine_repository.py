import logging
from typing import List, Optional
from sqlalchemy.exc import IntegrityError

from app.models.database import Session, Machine, Upload, Company

logger = logging.getLogger(__name__)


def create_machine(data: dict) -> Optional[Machine]:
    db = Session()
    try:
        machine = Machine(**data)
        db.add(machine)
        db.commit()
        db.refresh(machine)
        return machine
    except IntegrityError:
        db.rollback()
        logger.exception("Failed to create machine")
        return None
    finally:
        db.close()


def get_machine(machine_id: str) -> Optional[dict]:
    db = Session()
    try:
        machine = db.query(Machine).filter(Machine.id == machine_id).first()
        if not machine:
            return None
        return {
            "id": machine.id,
            "name": machine.name,
            "equipment_type": machine.equipment_type,
            "manufacturer": machine.manufacturer,
            "model": machine.model,
            "serial_number": machine.serial_number,
            "location": machine.location,
            "operating_conditions": machine.operating_conditions,
            "company_id": machine.company_id,
            "created_at": machine.created_at.isoformat() if machine.created_at else None,
        }
    finally:
        db.close()


def list_machines(company_id: Optional[int] = None) -> List[dict]:
    db = Session()
    try:
        query = db.query(Machine)
        if company_id is not None:
            query = query.filter(Machine.company_id == company_id)
        machines = query.all()
        return [
            {
                "id": m.id,
                "name": m.name,
                "equipment_type": m.equipment_type,
                "manufacturer": m.manufacturer,
                "model": m.model,
                "serial_number": m.serial_number,
                "location": m.location,
                "company_id": m.company_id,
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in machines
        ]
    finally:
        db.close()


def delete_machine(machine_id: str) -> bool:
    db = Session()
    try:
        machine = db.query(Machine).filter(Machine.id == machine_id).first()
        if not machine:
            return False
        db.delete(machine)
        db.commit()
        return True
    except Exception:
        db.rollback()
        logger.exception("Failed to delete machine %s", machine_id)
        return False
    finally:
        db.close()


def get_manuals(machine_id: str) -> List[dict]:
    db = Session()
    try:
        uploads = db.query(Upload).filter(
            Upload.machine_id == machine_id,
            Upload.category == "manual",
        ).all()
        return [
            {
                "id": u.id,
                "filename": u.filename,
                "chunk_count": u.chunk_count,
                "uploaded_at": u.uploaded_at.isoformat() if u.uploaded_at else None,
            }
            for u in uploads
        ]
    finally:
        db.close()


def add_manual(machine_id: str, filename: str, original_path: Optional[str] = None) -> Optional[Upload]:
    db = Session()
    try:
        upload = Upload(
            machine_id=machine_id,
            filename=filename,
            original_path=original_path,
            category="manual",
        )
        db.add(upload)
        db.commit()
        db.refresh(upload)
        return upload
    except Exception:
        db.rollback()
        logger.exception("Failed to add manual for %s", machine_id)
        return None
    finally:
        db.close()


def update_manual_chunks(upload_id: int, chunk_count: int) -> bool:
    db = Session()
    try:
        upload = db.query(Upload).filter(Upload.id == upload_id).first()
        if not upload:
            return False
        upload.chunk_count = chunk_count
        db.commit()
        return True
    except Exception:
        db.rollback()
        return False
    finally:
        db.close()


def seed_if_empty():
    from app.models.machines import Company
    db = Session()
    try:
        if db.query(Company).count() == 0:
            company = Company(name="Default Company")
            db.add(company)
            db.commit()
            db.refresh(company)
            return company
        return db.query(Company).first()
    finally:
        db.close()


def get_or_create_company(name: str) -> Optional[Company]:
    db = Session()
    try:
        company = db.query(Company).filter(Company.name == name).first()
        if company:
            return company
        company = Company(name=name)
        db.add(company)
        db.commit()
        db.refresh(company)
        return company
    except Exception:
        db.rollback()
        logger.exception("Failed to get/create company %s", name)
        return None
    finally:
        db.close()

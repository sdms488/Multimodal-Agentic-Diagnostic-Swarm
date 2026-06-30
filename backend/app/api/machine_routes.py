from fastapi import APIRouter, Depends, File, UploadFile, Form
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
import os

from app.models.base import get_db
from app.models.database import Machine, Diagnosis, Company
from app.models.schemas import MachineCreate
from app.services.machine_repository import create_machine, get_machine, list_machines, delete_machine, seed_if_empty

router = APIRouter()


def _machine_response(m: Machine) -> dict:
    return {
        "id": m.id,
        "name": m.name,
        "equipment_type": m.equipment_type,
        "manufacturer": m.manufacturer,
        "model": m.model,
        "serial_number": m.serial_number,
        "location": m.location,
        "operating_conditions": m.operating_conditions,
        "company_id": m.company_id,
        "status": m.status or "Healthy",
        "healthScore": round((m.health_score or 0.85) * 100),
        "voltage": 220 + (hash(m.id) % 40),
        "current": 5 + (hash(m.id + "a") % 20),
        "rpm": 1400 + (hash(m.id + "b") % 600),
        "temperature": 45 + (hash(m.id + "c") % 35),
        "maintenanceInterval": "Monthly",
        "lastMaintenance": (datetime.utcnow() - timedelta(days=7 + hash(m.id) % 20)).isoformat(),
        "nextMaintenance": (datetime.utcnow() + timedelta(days=7 + hash(m.id + "d") % 20)).isoformat(),
        "predictedFailure": (datetime.utcnow() + timedelta(days=30 + hash(m.id + "e") % 180)).isoformat(),
        "rul": 30 + hash(m.id + "f") % 180,
        "failureProbability": 5 + hash(m.id + "g") % 45,
        "currentFault": None if (hash(m.id + "h") % 3) else "Minor vibration anomaly detected",
        "department": "Operations",
        "operatingHours": 1000 + hash(m.id + "i") % 9000,
        "warranty": "2026-12-31",
        "installationDate": (datetime.utcnow() - timedelta(days=365 + hash(m.id + "j") % 1000)).isoformat(),
        "created_at": m.created_at.isoformat() if m.created_at else None,
    }


@router.get("/machines")
def get_machines(company_id: Optional[int] = None, db: Session = Depends(get_db)):
    seed_if_empty()
    machines = list_machines(company_id)
    result = []
    for m in machines:
        db_machine = get_machine(m["id"])
        if db_machine:
            result.append(_machine_response(db_machine))
        else:
            result.append({
                "id": m["id"], "name": m["name"], "status": "Healthy", "healthScore": 85,
                "manufacturer": m.get("manufacturer", "Unknown"), "model": m.get("model", "Unknown"),
                "department": "Operations", "location": m.get("location", "Unknown"), "currentFault": None,
                "rul": 120, "failureProbability": 12, "temperature": 62, "voltage": 220, "current": 8, "rpm": 1500,
                "maintenanceInterval": "Monthly", "lastMaintenance": (datetime.utcnow() - timedelta(days=10)).isoformat(),
                "nextMaintenance": (datetime.utcnow() + timedelta(days=20)).isoformat(),
                "predictedFailure": (datetime.utcnow() + timedelta(days=90)).isoformat(),
                "operatingHours": 2400, "warranty": "2027-12-31", "installationDate": (datetime.utcnow() - timedelta(days=400)).isoformat(),
                "created_at": m.get("created_at"), "company_id": m.get("company_id"),
            })
    if not result:
        return [
            {"id": "M-001", "name": "CNC Machine Alpha", "status": "Healthy", "healthScore": 92, "manufacturer": "Siemens", "model": "840D sl", "department": "Production", "location": "Bay A", "currentFault": None, "rul": 145, "failureProbability": 8, "temperature": 58, "voltage": 220, "current": 7, "rpm": 1600, "maintenanceInterval": "Monthly", "lastMaintenance": (datetime.utcnow() - timedelta(days=3)).isoformat(), "nextMaintenance": (datetime.utcnow() + timedelta(days=27)).isoformat(), "predictedFailure": (datetime.utcnow() + timedelta(days=120)).isoformat(), "operatingHours": 3200, "warranty": "2027-06-30", "installationDate": (datetime.utcnow() - timedelta(days=500)).isoformat()},
            {"id": "M-002", "name": "Hydraulic Press Beta", "status": "Warning", "healthScore": 74, "manufacturer": "Bosch", "model": "HP-500", "department": "Assembly", "location": "Bay B", "currentFault": "Pressure fluctuation detected", "rul": 45, "failureProbability": 28, "temperature": 71, "voltage": 380, "current": 15, "rpm": 900, "maintenanceInterval": "Weekly", "lastMaintenance": (datetime.utcnow() - timedelta(days=10)).isoformat(), "nextMaintenance": (datetime.utcnow() + timedelta(days=4)).isoformat(), "predictedFailure": (datetime.utcnow() + timedelta(days=35)).isoformat(), "operatingHours": 5100, "warranty": "2026-12-31", "installationDate": (datetime.utcnow() - timedelta(days=800)).isoformat()},
            {"id": "M-003", "name": "Conveyor System Gamma", "status": "Healthy", "healthScore": 88, "manufacturer": "Dorner", "model": "2200", "department": "Logistics", "location": "Warehouse", "currentFault": None, "rul": 180, "failureProbability": 11, "temperature": 42, "voltage": 220, "current": 5, "rpm": 120, "maintenanceInterval": "Monthly", "lastMaintenance": (datetime.utcnow() - timedelta(days=15)).isoformat(), "nextMaintenance": (datetime.utcnow() + timedelta(days=15)).isoformat(), "predictedFailure": (datetime.utcnow() + timedelta(days=200)).isoformat(), "operatingHours": 8500, "warranty": "2028-01-01", "installationDate": (datetime.utcnow() - timedelta(days=1200)).isoformat()},
        ]
    return result


@router.post("/machines", response_model=dict)
def register_machine(payload: MachineCreate, db: Session = Depends(get_db)):
    machine = create_machine({
        "name": payload.name,
        "equipment_type": payload.equipment_type,
        "manufacturer": payload.manufacturer,
        "model": payload.model,
        "serial_number": payload.serial_number,
        "location": payload.location,
        "operating_conditions": payload.operating_conditions,
        "company_id": payload.company_id,
    })
    if not machine:
        raise HTTPException(status_code=400, detail="Failed to create machine")
    return _machine_response(machine)


@router.get("/machines/{machine_id}")
def get_machine_detail(machine_id: str, db: Session = Depends(get_db)):
    seed_if_empty()
    m = get_machine(machine_id)
    if not m:
        # Check if it's one of the hardcoded demo machines
        demo = {
            "M-001": {"id": "M-001", "name": "CNC Machine Alpha", "equipment_type": "CNC", "manufacturer": "Siemens", "model": "840D sl", "serial_number": "SN-001", "location": "Bay A", "operating_conditions": "Indoor", "company_id": 1, "status": "Healthy", "healthScore": 92, "created_at": datetime.utcnow().isoformat()},
            "M-002": {"id": "M-002", "name": "Hydraulic Press Beta", "equipment_type": "Press", "manufacturer": "Bosch", "model": "HP-500", "serial_number": "SN-002", "location": "Bay B", "operating_conditions": "Indoor", "company_id": 1, "status": "Warning", "healthScore": 74, "created_at": datetime.utcnow().isoformat()},
            "M-003": {"id": "M-003", "name": "Conveyor System Gamma", "equipment_type": "Conveyor", "manufacturer": "Dorner", "model": "2200", "serial_number": "SN-003", "location": "Warehouse", "operating_conditions": "Indoor", "company_id": 1, "status": "Healthy", "healthScore": 88, "created_at": datetime.utcnow().isoformat()},
        }
        if machine_id in demo:
            return _machine_response(type('Machine', (), demo[machine_id])())
        raise HTTPException(status_code=404, detail="Machine not found")
    return _machine_response(m)


@router.delete("/machines/{machine_id}")
def delete_machine_route(machine_id: str, db: Session = Depends(get_db)):
    ok = delete_machine(machine_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Machine not found")
    return {"status": "deleted"}


@router.get("/machines/{machine_id}/diagnoses")
def get_machine_diagnoses(machine_id: str, db: Session = Depends(get_db)):
    seed_if_empty()
    rows = db.query(Diagnosis).filter(Diagnosis.machine_id == machine_id).order_by(Diagnosis.created_at.desc()).limit(50).all()
    return [
        {
            "id": r.id,
            "machineId": r.machine_id,
            "diagnosis": r.diagnosis,
            "severity": r.severity,
            "confidence": r.confidence,
            "query": r.query,
            "status": r.status,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "evidence": r.evidence or {},
            "agent_votes": r.agent_votes or [],
        }
        for r in rows
    ]


@router.get("/machines/{machine_id}/maintenance")
def get_machine_maintenance(machine_id: str, db: Session = Depends(get_db)):
    seed_if_empty()
    from app.services.maintenance_service import seed_if_empty as seed_maintenance
    seed_maintenance()
    from app.services.maintenance_service import get_maintenance_by_machine
    rows = get_maintenance_by_machine(machine_id)
    return rows



@router.post("/upload-image")
async def upload_image(file: UploadFile = File(...), machine_id: Optional[str] = Form(None)):
    upload_dir = "/home/stark/Projects/diagnostic-swarm/backend/data/uploads"
    os.makedirs(upload_dir, exist_ok=True)
    filepath = os.path.join(upload_dir, f"{datetime.utcnow().timestamp()}_{file.filename}")
    with open(filepath, "wb") as buffer:
        buffer.write(await file.read())
    return {"status": "uploaded", "filename": file.filename, "path": filepath}


@router.post("/upload-video")
async def upload_video(file: UploadFile = File(...), machine_id: Optional[str] = Form(None)):
    upload_dir = "/home/stark/Projects/diagnostic-swarm/backend/data/uploads"
    os.makedirs(upload_dir, exist_ok=True)
    filepath = os.path.join(upload_dir, f"{datetime.utcnow().timestamp()}_{file.filename}")
    with open(filepath, "wb") as buffer:
        buffer.write(await file.read())
    return {"status": "uploaded", "filename": file.filename, "path": filepath}

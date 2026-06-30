import logging
import os
import sys
from contextlib import asynccontextmanager

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ENV_PATH = os.path.join(BASE_DIR, ".env")
load_dotenv(ENV_PATH, override=True)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.admin_routes import router as admin_router
from app.api.auth_routes import router as auth_router
from app.api.diagnose_routes import diagnose, get_supervisor, router as diagnose_router
from app.api.diagnosis_api_routes import router as diagnosis_api_router
from app.api.electrical_routes import router as electrical_router
from app.api.machine_routes import router as machine_router
from app.api.maintenance_routes import router as maintenance_router
from app.api.mechanical_routes import router as mechanical_router
from app.api.platform_routes import router as platform_router
from app.api.report_routes import router as report_router
from app.api.routes import router as root_router
from app.api.safety_routes import router as safety_router
from app.api.upload_routes import router as upload_router
from app.api.websocket_routes import router as websocket_router
from app.models.schemas import SwarmDiagnosisResponse
from app.services.machine_repository import seed_if_empty
from app.services.maintenance_service import seed_if_empty as seed_maintenance_if_empty

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)

FRONTEND_ORIGINS = os.getenv(
    "DIAGNOSTIC_SWARM_CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173",
).split(",")


@asynccontextmanager
async def lifespan(_: FastAPI):
    from app.models.base import init_db
    init_db()
    seed_if_empty()
    seed_maintenance_if_empty()
    auto_load = os.getenv("DIAGNOSTIC_SWARM_AUTO_INDEX", "true").lower() not in {
        "0",
        "false",
        "no",
    }
    if auto_load:
        try:
            get_supervisor()
        except Exception:
            logging.getLogger(__name__).warning("Supervisor warm-up skipped")
    yield


app = FastAPI(
    title="Multimodal Agentic Diagnostic Swarm",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in FRONTEND_ORIGINS if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(root_router)
app.include_router(auth_router)
app.include_router(machine_router)
app.include_router(admin_router)
app.include_router(websocket_router)
app.include_router(diagnosis_api_router)
app.include_router(platform_router)
app.include_router(diagnose_router)
app.add_api_route(
    "/diagnose",
    diagnose,
    methods=["POST"],
    response_model=SwarmDiagnosisResponse,
    tags=["diagnostic-swarm"],
)
app.include_router(mechanical_router)
app.include_router(electrical_router)
app.include_router(safety_router)
app.include_router(maintenance_router)
app.include_router(upload_router)
app.include_router(report_router)

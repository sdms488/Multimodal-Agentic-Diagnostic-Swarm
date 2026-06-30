from pydantic import BaseModel, Field
from app.models.schemas import (
    SwarmDiagnosisRequest,
    SwarmDiagnosisResponse,
    ChatAskRequest,
    ChatAskResponse,
    MachineCreate,
    MachineResponse,
)
from typing import Optional, List, Dict, Any


class HealthResponse(BaseModel):
    status: str
    version: str
    agents_loaded: int


class ManualUploadResponse(BaseModel):
    manual_id: int
    filename: str
    chunk_count: int
    message: str


class ManualResponse(BaseModel):
    id: int
    machine_id: str
    filename: str
    chunk_count: int
    uploaded_at: Optional[str] = None


class PredictionRequest(BaseModel):
    machine_id: str
    prediction_type: str = "failure_forecast"


class PredictionResponse(BaseModel):
    prediction_id: int
    machine_id: str
    prediction_type: str
    result: Dict[str, Any] = {}
    confidence: float
    created_at: Optional[str] = None


class ReportListResponse(BaseModel):
    reports: List[Dict[str, Any]] = []


class ErrorResponse(BaseModel):
    status: str = "error"
    detail: str
    timestamp: Optional[str] = None


class SuccessResponse(BaseModel):
    status: str = "success"
    data: Optional[Any] = None
    message: Optional[str] = None


class LoginRequest(BaseModel):
    email: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]


class PaginatedResponse(BaseModel):
    items: List[Any] = []
    total: int = 0
    page: int = 1
    page_size: int = 20

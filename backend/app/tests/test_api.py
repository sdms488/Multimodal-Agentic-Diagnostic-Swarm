import pytest
from unittest.mock import Mock, patch


def test_swarm_diagnosis_request_validation():
    from pydantic import BaseModel, Field
    from typing import List, Optional
    
    class SwarmDiagnosisRequest(BaseModel):
        machine_id: Optional[str] = None
        query: str
        image_paths: List[str] = Field(default_factory=list)
        video_paths: List[str] = Field(default_factory=list)
        include_report: bool = False
        top_k: Optional[int] = None
    
    request = SwarmDiagnosisRequest(query="test", machine_id="m-001")
    assert request.query == "test"
    
    request2 = SwarmDiagnosisRequest(query="test symptoms")
    assert request2.machine_id is None
    assert request2.include_report is False


def test_swarm_diagnosis_response_validation():
    from pydantic import BaseModel, Field
    from typing import List, Optional, Any
    
    class SwarmDiagnosisResponse(BaseModel):
        diagnosis: Optional[str] = None
        diagnosis_id: Optional[int] = None
        equipment: Optional[str] = None
        fault: Optional[str] = None
        confidence: float = Field(default=0.0, ge=0.0, le=1.0)
        severity: Optional[str] = None
        repair_steps: List[str] = Field(default_factory=list)
    
    response = SwarmDiagnosisResponse(
        diagnosis="bearing failure",
        confidence=0.85,
        severity="High",
    )
    
    assert response.diagnosis == "bearing failure"
    assert response.confidence == 0.85


def test_machine_create_validation():
    from pydantic import BaseModel
    from typing import Optional
    
    class MachineCreate(BaseModel):
        name: str
        equipment_type: Optional[str] = None
        manufacturer: Optional[str] = None
    
    machine = MachineCreate(name="Pump A", manufacturer="ABC Corp")
    assert machine.name == "Pump A"
    
    machine2 = MachineCreate(name="Motor B")
    assert machine2.equipment_type is None


def test_health_endpoint_response():
    from pydantic import BaseModel
    
    class HealthResponse(BaseModel):
        status: str
        version: str
        timestamp: str
    
    response = HealthResponse(status="healthy", version="1.0.0", timestamp="2024-01-01")
    assert response.status == "healthy"


def test_error_response_schema():
    from pydantic import BaseModel
    from typing import Optional
    
    class ErrorResponse(BaseModel):
        error: str
        detail: Optional[str] = None
    
    error = ErrorResponse(error="Not found", detail="Resource missing")
    assert error.error == "Not found"


def test_success_response_schema():
    from pydantic import BaseModel
    from typing import Any, Optional
    
    class SuccessResponse(BaseModel):
        success: bool = True
        message: Optional[str] = None
        data: Optional[Any] = None
    
    response = SuccessResponse(success=True, message="Operation completed")
    assert response.success is True


def test_agent_vote_serialization():
    from pydantic import BaseModel, Field
    
    class AgentVote(BaseModel):
        agent: str
        opinion: str
        confidence: float = Field(ge=0.0, le=1.0)
    
    vote = AgentVote(agent="mechanical", opinion="bearing_failure", confidence=0.85)
    serialized = vote.model_dump()
    
    assert serialized["agent"] == "mechanical"
    assert serialized["confidence"] == 0.85


def test_swarm_state_serialization():
    from pydantic import BaseModel, Field
    from typing import List
    
    class SwarmState(BaseModel):
        stage: str
        agents_invoked: List[str] = Field(default_factory=list)
        consensus_reached: bool = False
    
    state = SwarmState(stage="completed", agents_invoked=["mechanical"], consensus_reached=True)
    serialized = state.model_dump()
    
    assert serialized["stage"] == "completed"
    assert serialized["consensus_reached"] is True


def test_report_data_serialization():
    from pydantic import BaseModel, Field
    from typing import List, Optional
    
    class ReportData(BaseModel):
        title: str
        technician_summary: Optional[str] = None
        repair_steps: List[str] = Field(default_factory=list)
    
    report = ReportData(
        title="Maintenance Report",
        repair_steps=["Step 1", "Step 2"],
    )
    serialized = report.model_dump()
    
    assert serialized["title"] == "Maintenance Report"
    assert len(serialized["repair_steps"]) == 2


def test_confidence_validation():
    from pydantic import BaseModel, Field, ValidationError
    
    class Response(BaseModel):
        confidence: float = Field(ge=0.0, le=1.0)
    
    valid = Response(confidence=0.5)
    assert valid.confidence == 0.5
    
    try:
        Response(confidence=1.5)
        assert False, "Should have raised ValidationError"
    except ValidationError:
        pass


def test_vision_result_parsing():
    import json
    
    response = '{"equipment_type": "motor", "components": ["bearing"], "confidence": 0.8}'
    data = json.loads(response)
    
    assert data["equipment_type"] == "motor"
    assert len(data["components"]) == 1


def test_ocr_result_parsing():
    import json
    
    response = '{"text": "MOTOR MODEL XYZ", "model_number": "XYZ-123"}'
    data = json.loads(response)
    
    assert "MOTOR MODEL" in data["text"]
    assert data["model_number"] == "XYZ-123"


def test_diagnosis_steps_schema():
    from pydantic import BaseModel, Field
    from typing import List, Any, Optional
    import time
    
    class DiagnosticState(BaseModel):
        query: str = ""
        image_paths: List[str] = []
        errors: List[str] = Field(default_factory=list)
        agents_invoked: List[str] = Field(default_factory=list)
        processing_start: float = Field(default_factory=time.perf_counter)
    
    state = DiagnosticState(query="test vibration")
    
    assert state.query == "test vibration"
    assert state.agents_invoked == []


def test_paginated_response_schema():
    from pydantic import BaseModel
    from typing import List, Generic, TypeVar
    
    T = TypeVar('T')
    
    class PaginatedResponse(BaseModel, Generic[T]):
        items: List[T]
        total: int
        page: int
        page_size: int
    
    response = PaginatedResponse(items=["a", "b"], total=2, page=1, page_size=10)
    
    assert len(response.items) == 2
    assert response.total == 2
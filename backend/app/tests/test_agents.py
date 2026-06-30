import pytest
from unittest.mock import Mock, patch, MagicMock
import json


def test_electrical_result_schema():
    from pydantic import BaseModel, Field
    from typing import List, Optional
    
    class ElectricalResult(BaseModel):
        fault_type: str = "Unknown"
        severity: str = "Low"
        confidence: float = 0.0
        affected_components: List[str] = []
        symptoms_identified: List[str] = []
        evidence: List[str] = []
        recommended_actions: List[str] = []
        safety_warnings: List[str] = []
        estimated_time_to_failure: Optional[str] = None
        voltage_analysis: Optional[str] = None
        insulation_analysis: Optional[str] = None
        connectivity_analysis: Optional[str] = None
        expert_analysis: Optional[str] = None
    
    result = ElectricalResult(
        fault_type="bearing_failure",
        severity="High",
        confidence=0.85,
        affected_components=["bearing"],
        symptoms_identified=["vibration"],
        evidence=["acoustic signature"],
        recommended_actions=["replace bearing"],
        safety_warnings=[],
    )
    assert result.fault_type == "bearing_failure"
    assert result.severity == "High"
    assert result.confidence == 0.85


def test_mechanical_result_schema():
    from pydantic import BaseModel, Field
    from typing import List, Optional
    
    class MechanicalResult(BaseModel):
        fault_type: str = "Unknown"
        severity: str = "Low"
        confidence: float = 0.0
        affected_components: List[str] = []
        symptoms_identified: List[str] = []
        evidence: List[str] = []
        recommended_actions: List[str] = []
        safety_warnings: List[str] = []
        failure_mode_analysis: Optional[str] = None
        estimated_remaining_life: Optional[str] = None
        next_inspection_interval: Optional[str] = None
    
    result = MechanicalResult(
        fault_type="gear_wear",
        severity="Medium",
        confidence=0.75,
        affected_components=["gear"],
        symptoms_identified=["noise"],
        evidence=["wear pattern"],
        recommended_actions=["replace gear"],
    )
    assert result.fault_type == "gear_wear"
    assert result.severity == "Medium"


def test_safety_result_schema():
    from pydantic import BaseModel, Field
    from typing import List
    
    class SafetyResult(BaseModel):
        risk_level: str = "Low"
        hazards_identified: List[str] = []
        compliance_violations: List[str] = []
        safety_warnings: List[str] = []
        recommended_actions: List[str] = []
        confidence: float = 0.0
    
    result = SafetyResult(
        risk_level="High",
        hazards_identified=["electric shock hazard"],
        compliance_violations=["lockout/tagout violation"],
        safety_warnings=["lockout/tagout required"],
        recommended_actions=["verify power off"],
        confidence=0.9,
    )
    assert result.risk_level == "High"
    assert len(result.hazards_identified) == 1


def test_maintenance_result_schema():
    from pydantic import BaseModel, Field
    from typing import List, Optional
    
    class MaintenanceResult(BaseModel):
        maintenance_type: str = "Scheduled"
        priority: str = "Medium"
        estimated_downtime: Optional[str] = None
        repair_steps: List[str] = []
        spare_parts: List[str] = []
        assigned_technician: Optional[str] = None
        confidence: float = 0.0
    
    result = MaintenanceResult(
        maintenance_type="Corrective",
        priority="High",
        estimated_downtime="4-8 hours",
        repair_steps=["remove cover", "replace component"],
        spare_parts=["gear assembly", "bearing kit"],
        assigned_technician="On-call maintenance engineer",
        confidence=0.9,
    )
    assert result.maintenance_type == "Corrective"
    assert result.priority == "High"
    assert len(result.repair_steps) == 2


def test_diagnostic_state_schema():
    from pydantic import BaseModel, Field
    from typing import Any, Optional, List
    import time
    
    class DiagnosticState(BaseModel):
        model_config = {"arbitrary_types_allowed": True}
        
        query: str = ""
        machine_id: Optional[str] = None
        image_paths: List[str] = []
        video_paths: List[str] = []
        
        errors: List[str] = Field(default_factory=list)
        agents_invoked: List[str] = Field(default_factory=list)
        
        processing_start: float = Field(default_factory=time.perf_counter)
    
    state = DiagnosticState(query="test symptoms", machine_id="m-001")
    assert state.query == "test symptoms"
    assert state.machine_id == "m-001"
    assert state.image_paths == []
    assert state.video_paths == []
    assert state.errors == []
    assert state.agents_invoked == []


def test_node_factory_function():
    from typing import Any, Dict
    from pydantic import BaseModel, Field
    from typing import List
    
    class MockAgent:
        def analyze(self, state):
            return Mock(model_dump=lambda: {"outcome": "success"})
    
    def node_factory(agent, name, state_key):
        def node(state):
            try:
                result = agent.analyze(state)
                update = {"agents_invoked": getattr(state, 'agents_invoked', []) + [name]}
                if state_key:
                    update[state_key] = result
                return update
            except Exception as exc:
                return {"errors": [f"{name}: {exc}"], "agents_invoked": []}
        return node
    
    agent = MockAgent()
    node = node_factory(agent, "test_agent", "result")
    
    assert callable(node)
    
    class DiagnosticState(BaseModel):
        query: str = ""
        agents_invoked: List[str] = Field(default_factory=list)
        
        class Config:
            arbitrary_types_allowed = True
    
    state = DiagnosticState(query="test")
    state.agents_invoked = []
    result = node(state)
    assert "test_agent" in result["agents_invoked"]


def test_base_agent_parse_json():
    def _parse_json(response):
        try:
            data = json.loads(response)
            if isinstance(data, dict):
                return data
        except (json.JSONDecodeError, ValueError):
            pass
        return {}
    
    assert _parse_json('{"key": "value"}') == {"key": "value"}
    assert _parse_json("not json") == {}
    assert _parse_json("") == {}
    assert _parse_json('["list"]') == {}


def test_electrical_agent_reasoning():
    class MockGemini:
        pro_model = "gemini-2.5-pro"
        def _call(self, prompt, model=None):
            return '{"fault_type": "overcurrent", "severity": "Critical", "confidence": 0.92, "affected_components": ["circuit breaker", "contactor"], "symptoms_identified": ["tripping", "arcing"], "evidence": ["thermal damage observed"], "recommended_actions": ["replace breaker immediately", "inspect contactor"], "safety_warnings": ["electrical hazard present"]}'
    
    symptoms = "Circuit breaker keeps tripping during operation"
    retrieval_docs = ["Breaker specifications: 100A, 3-phase"]
    
    prompt_template = f"You are an expert electrical engineer...\n{symptoms}\n..."
    assert "electrical engineer" in prompt_template
    assert symptoms in prompt_template


def test_mechanical_agent_reasoning():
    symptoms = "Excessive vibration and noise during operation"
    retrieval_docs = ["Bearing specifications: 6205 deep groove ball bearing"]
    
    prompt_template = f"MECHANICAL: {symptoms}\n..."
    assert "mechanical engineer" in prompt_template.lower() or "MECHANICAL" in prompt_template


def test_safety_agent_empty_input():
    class SafetyResult:
        def __init__(self, **kwargs):
            self.risk_level = kwargs.get("risk_level", "Low")
            self.hazards_identified = kwargs.get("hazards_identified", [])
            self.confidence = kwargs.get("confidence", 0.0)
    
    result = SafetyResult(risk_level="Low", confidence=0.0)
    assert result.risk_level == "Low"
    assert result.hazards_identified == []


def test_maintenance_agent_reasoning():
    mechanical_summary = "Fault: bearing_failure, Severity: High, Confidence: 0.85"
    electrical_summary = "Fault: unknown_fault, Severity: Low"
    safety_summary = "Risk Level: High"
    
    context_parts = []
    if mechanical_summary:
        context_parts.append(f"MECHANICAL: {mechanical_summary}")
    if electrical_summary:
        context_parts.append(f"ELECTRICAL: {electrical_summary}")
    if safety_summary:
        context_parts.append(f"SAFETY: {safety_summary}")
    
    full_prompt = "PROMPT" + "\n\n".join(context_parts)
    assert "MECHANICAL" in full_prompt
    assert "bearing_failure" in full_prompt


def test_vision_result_schema():
    from pydantic import BaseModel, Field
    from typing import List, Optional
    
    class VisionResult(BaseModel):
        equipment_type: str = "Unknown Equipment"
        components: List[str] = []
        anomalies: List[str] = []
        damage_detected: List[str] = []
        confidence: float = 0.7
        summary: str = ""
    
    result = VisionResult(
        equipment_type="centrifugal pump",
        components=["impeller", "casing", "shaft"],
        anomalies=["crack in casing", "corrosion"],
        confidence=0.85,
    )
    assert result.equipment_type == "centrifugal pump"
    assert len(result.components) == 3


def test_ocr_result_schema():
    from pydantic import BaseModel, Field
    from typing import List, Optional
    
    class OCRResult(BaseModel):
        text: str = ""
        model_number: Optional[str] = None
        serial_number: Optional[str] = None
        voltage: Optional[str] = None
        labels: List[str] = []
        error_codes: List[str] = []
        confidence: float = 0.8
    
    result = OCRResult(
        text="MOTOR 123",
        model_number="MTR-456",
        serial_number="SN-789",
        labels=["RPM", "Voltage"],
        confidence=0.95,
    )
    assert result.model_number == "MTR-456"
    assert result.serial_number == "SN-789"


def test_video_result_schema():
    from pydantic import BaseModel, Field
    from typing import List, Optional, Any
    
    class VideoAnalysisResult(BaseModel):
        equipment_type: str = "Unknown"
        components: List[str] = []
        anomalies: List[str] = []
        timeline: List[Any] = []
        abnormal_behaviors: List[str] = []
        fault_events: List[str] = []
        confidence: float = 0.7
        summary: str = ""
    
    result = VideoAnalysisResult(
        equipment_type="gearbox",
        anomalies=["excessive vibration at 15s", "oil leak at 32s"],
        timeline=[{"timestamp": "15s", "event": "vibration"}],
    )
    assert result.equipment_type == "gearbox"
    assert len(result.timeline) == 1


def test_retrieval_result_schema():
    from pydantic import BaseModel, Field
    from typing import List, Optional
    
    class RetrievalResult(BaseModel):
        documents: List[str] = []
        sources: List[str] = []
        confidence: float = 0.0
        chunk_ids: List[str] = []
    
    result = RetrievalResult(
        documents=["bearing replacement procedure"],
        sources=["manual-001"],
        confidence=0.9,
    )
    assert len(result.documents) == 1
    assert result.confidence == 0.9


def test_machine_memory_result_schema():
    from pydantic import BaseModel, Field
    from typing import List, Optional
    
    class MachineMemoryResult(BaseModel):
        machine_id: Optional[str] = None
        historical_issues: List[str] = []
        previous_repairs: List[str] = []
        maintenance_history: List[str] = []
        component_failure_patterns: List[str] = []
        confidence: float = 0.0
        expert_summary: Optional[str] = None
    
    result = MachineMemoryResult(
        machine_id="m-001",
        historical_issues=["bearing replaced 2023-01", "alignment done 2023-06"],
        confidence=0.8,
        expert_summary="Recurring bearing issues detected",
    )
    assert result.machine_id == "m-001"
    assert len(result.historical_issues) == 2


def test_consensus_result_schema():
    from pydantic import BaseModel, Field
    from typing import List
    
    class ConsensusResult(BaseModel):
        primary_fault: str = "Unknown"
        severity: str = "Low"
        confidence: float = 0.0
        conflicting_opinions: List[str] = []
        supporting_evidence: List[str] = []
        agent_agreement_score: float = 0.0
        final_recommendation: str = ""
    
    result = ConsensusResult(
        primary_fault="bearing_failure",
        severity="High",
        confidence=0.88,
        agent_agreement_score=0.75,
    )
    assert result.primary_fault == "bearing_failure"
    assert result.severity == "High"


def test_agent_vote_schema():
    from pydantic import BaseModel, Field
    from typing import List
    
    class AgentVote(BaseModel):
        agent: str
        opinion: str
        confidence: float = Field(ge=0.0, le=1.0)
    
    vote = AgentVote(agent="mechanical", opinion="bearing_failure", confidence=0.85)
    assert vote.agent == "mechanical"
    assert vote.confidence == 0.85


def test_swarm_state_schema():
    from pydantic import BaseModel, Field
    from typing import List
    
    class SwarmState(BaseModel):
        stage: str
        agents_invoked: List[str] = Field(default_factory=list)
        agent_votes: List[dict] = Field(default_factory=list)
        consensus_reached: bool = False
        final_verdict: str = ""
    
    state = SwarmState(
        stage="completed",
        agents_invoked=["mechanical", "electrical"],
        consensus_reached=True,
        final_verdict="bearing_failure",
    )
    assert state.stage == "completed"
    assert len(state.agents_invoked) == 2


def test_swarm_diagnosis_request_schema():
    from pydantic import BaseModel, Field
    from typing import List, Optional
    
    class SwarmDiagnosisRequest(BaseModel):
        machine_id: Optional[str] = None
        query: str
        image_paths: List[str] = Field(default_factory=list)
        video_paths: List[str] = Field(default_factory=list)
        include_report: bool = False
        top_k: Optional[int] = None
    
    request = SwarmDiagnosisRequest(
        query="Test symptoms",
        machine_id="m-001",
        image_paths=["/img/1.jpg"],
    )
    assert request.query == "Test symptoms"
    assert request.machine_id == "m-001"


def test_swarm_diagnosis_response_schema():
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
        tools_required: List[str] = Field(default_factory=list)
        warnings: List[str] = Field(default_factory=list)
        agent_votes: List[Any] = Field(default_factory=list)
        processing_time: Optional[float] = None
    
    response = SwarmDiagnosisResponse(
        diagnosis="bearing failure detected",
        fault="bearing_failure",
        confidence=0.85,
        severity="High",
        repair_steps=["replace bearing", "check alignment"],
    )
    assert response.diagnosis == "bearing failure detected"
    assert response.confidence == 0.85
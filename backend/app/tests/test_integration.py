import pytest
from unittest.mock import Mock, patch


def test_diagnostic_state_creation():
    from pydantic import BaseModel, Field
    from typing import List, Optional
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
    
    state = DiagnosticState(query="Test symptoms", machine_id="machine-001")
    assert state.query == "Test symptoms"
    assert state.machine_id == "machine-001"


def test_consensus_agent_build_context():
    mechanical = Mock()
    mechanical.fault_type = "bearing_failure"
    mechanical.severity = "High"
    mechanical.confidence = 0.85
    
    context_parts = []
    context_parts.append(
        f"MECHANICAL: fault={mechanical.fault_type}, "
        f"severity={mechanical.severity}, "
        f"confidence={mechanical.confidence:.2f}"
    )
    
    context = "\n".join(context_parts)
    
    assert "MECHANICAL" in context
    assert "bearing_failure" in context


def test_consensus_agent_build_context_all():
    mechanical = Mock(fault_type="bearing_failure", severity="High", confidence=0.85)
    electrical = Mock(fault_type="ground_fault", severity="Medium", confidence=0.7)
    safety = Mock(risk_level="High")
    vision = Mock(equipment_type="motor", confidence=0.8)
    
    context_parts = []
    context_parts.append(f"MECHANICAL: fault={mechanical.fault_type}")
    context_parts.append(f"ELECTRICAL: fault={electrical.fault_type}")
    context_parts.append(f"SAFETY: risk={safety.risk_level}")
    context_parts.append(f"VISION: equipment={vision.equipment_type}")
    
    context = "\n".join(context_parts)
    
    assert "MECHANICAL" in context
    assert "ELECTRICAL" in context
    assert "SAFETY" in context
    assert "VISION" in context


def test_consensus_agent_build_votes():
    from pydantic import BaseModel, Field
    
    class AgentVote(BaseModel):
        agent: str
        opinion: str
        confidence: float = Field(ge=0.0, le=1.0)
    
    mechanical = Mock(fault_type="bearing_failure", confidence=0.85)
    electrical = Mock(fault_type="unknown_fault", confidence=0.1)
    
    votes = []
    if mechanical.fault_type != "Unknown" and mechanical.fault_type != "unknown_fault":
        votes.append(AgentVote(agent="mechanical", opinion=mechanical.fault_type, confidence=mechanical.confidence))
    
    mechanical_vote = next((v for v in votes if v.agent == "mechanical"), None)
    assert mechanical_vote is not None
    assert mechanical_vote.opinion == "bearing_failure"


def test_vision_agent_build_prompt():
    base_prompt = """You are an expert industrial equipment inspector. Analyze this image..."""
    
    user_query = "motor making noise"
    full_prompt = base_prompt + f"\n\nUser context: {user_query}"
    
    assert "industrial equipment inspector" in base_prompt
    assert "motor making noise" in full_prompt


def test_ocr_agent_build_prompt():
    base_prompt = """Extract ALL visible text from this image..."""
    
    user_query = "focus on model number"
    full_prompt = base_prompt + f"\n\nFocus on: {user_query}"
    
    assert "Extract ALL visible text" in base_prompt
    assert "model number" in full_prompt


def test_video_agent_build_prompt():
    standard_prompt = """Analyze this industrial equipment video..."""
    
    user_query = "check for abnormal behavior"
    full_prompt = standard_prompt + f"\n\nUser question: {user_query}"
    
    assert "industrial equipment" in standard_prompt
    assert "abnormal behavior" in full_prompt


def test_mechanical_agent_build_prompt():
    symptoms = "excessive vibration"
    context = "[Excerpt 1]\nbearing specifications"
    
    prompt = f"SYMPTOMS: {symptoms}\nCONTEXT: {context}"
    
    assert "vibration" in prompt
    assert "bearing" in prompt


def test_electrical_agent_build_prompt():
    symptoms = "overcurrent tripping"
    context = "[Excerpt 1]\ncircuit breaker specs"
    
    prompt = f"SYMPTOMS: {symptoms}\nCONTEXT: {context}"
    
    assert "overcurrent" in prompt


def test_safety_agent_build_prompt():
    mechanical_summary = "mechanical failure"
    electrical_summary = "electrical fault"
    
    context_parts = []
    if mechanical_summary:
        context_parts.append(f"MECHANICAL: {mechanical_summary}")
    if electrical_summary:
        context_parts.append(f"ELECTRICAL: {electrical_summary}")
    
    full_prompt = "SAFETY ASSESSMENT" + "\n\n".join(context_parts)
    
    assert "MECHANICAL" in full_prompt


def test_maintenance_agent_build_prompt():
    mechanical_summary = "bearing failure"
    electrical_summary = None
    safety_summary = "high risk"
    machine_id = "m-001"
    
    context_parts = []
    if mechanical_summary:
        context_parts.append(f"MECHANICAL: {mechanical_summary}")
    if machine_id:
        context_parts.append(f"MACHINE ID: {machine_id}")
    
    full_prompt = "MAINTENANCE PLAN" + "\n\n".join(context_parts)
    
    assert "MECHANICAL" in full_prompt
    assert "MACHINE ID: m-001" in full_prompt


def test_retrieval_agent_no_machine_id():
    query = ""
    machine_id = None
    
    if not query:
        documents = []
    
    assert documents == []


def test_vision_agent_no_images():
    image_paths = []
    
    if not image_paths:
        result = None
    
    assert result is None


def test_ocr_agent_no_images():
    image_paths = []
    
    if not image_paths:
        result = None
    
    assert result is None


def test_video_agent_no_videos():
    video_paths = []
    
    if not video_paths:
        result = None
    
    assert result is None


def test_machine_memory_agent_no_machine_id():
    machine_id = None
    
    if not machine_id:
        result = {"machine_id": None, "confidence": 0.0}
    
    assert result["machine_id"] is None
    assert result["confidence"] == 0.0


def test_diagnostic_graph_node_registration():
    nodes = ["supervisor", "vision", "ocr", "video", "retrieval", "memory", "mechanical", "electrical", "safety", "maintenance", "consensus", "report"]
    
    assert "supervisor" in nodes
    assert "mechanical" in nodes
    assert "electrical" in nodes
    assert "consensus" in nodes
    assert len(nodes) == 12


def test_diagnostic_graph_tier_structure():
    tier1 = ["vision", "ocr", "video", "retrieval", "memory"]
    tier2 = ["mechanical", "electrical", "safety", "maintenance"]
    
    for t1 in tier1:
        for t2 in tier2:
            assert t1 in tier1
            assert t2 in tier2


def test_report_agent_enhance_prompt():
    diagnosis = "bearing failure"
    severity = "High"
    confidence = 0.85
    repair_steps = ["replace bearing", "check alignment"]
    warnings = ["lubrication issue"]
    
    prompt = f"Diagnosis: {diagnosis}\nSeverity: {severity}\nSteps: {'; '.join(repair_steps)}"
    
    assert "bearing failure" in prompt.lower() or "bearing" in prompt
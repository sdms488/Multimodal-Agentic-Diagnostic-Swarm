from pydantic import BaseModel, Field
from typing import Optional, List, Any, Dict


class AgentVote(BaseModel):
    agent: str
    opinion: str
    confidence: float = Field(ge=0.0, le=1.0)


class SwarmState(BaseModel):
    stage: str
    agents_invoked: List[str] = Field(default_factory=list)
    agent_votes: List[AgentVote] = Field(default_factory=list)
    consensus_reached: bool = False
    final_verdict: Optional[str] = None


class ReportData(BaseModel):
    report_id: Optional[int] = None
    filename: Optional[str] = None
    title: str
    technician_summary: Optional[str] = None
    executive_summary: Optional[str] = None
    repair_steps: List[str] = Field(default_factory=list)
    tools_required: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    estimated_cost: Optional[str] = None
    downtime_estimate: Optional[str] = None


class SwarmDiagnosisRequest(BaseModel):
    machine_id: Optional[str] = None
    query: str
    image_paths: List[str] = Field(default_factory=list)
    video_paths: List[str] = Field(default_factory=list)
    include_report: bool = False
    top_k: Optional[int] = None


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
    agent_votes: List[Dict[str, Any]] = Field(default_factory=list)
    swarm_state: Optional[SwarmState] = None
    report: Optional[ReportData] = None
    processing_time: Optional[float] = None


class ChatAskRequest(BaseModel):
    machine_id: Optional[str] = None
    question: str
    session_id: Optional[str] = None


class ChatAskResponse(BaseModel):
    answer: str
    sources: List[str] = Field(default_factory=list)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class MachineCreate(BaseModel):
    name: str
    equipment_type: Optional[str] = None
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    location: Optional[str] = None
    operating_conditions: Optional[str] = None
    company_id: Optional[int] = None


class MachineResponse(BaseModel):
    id: str
    name: str
    equipment_type: Optional[str] = None
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    location: Optional[str] = None
    operating_conditions: Optional[str] = None
    company_id: Optional[int] = None
    created_at: Optional[str] = None


class OverallHealthResponse(BaseModel):
    health_score: float = Field(ge=0.0, le=1.0)
    status: str
    contributing_factors: List[str] = []
    recommended_actions: List[str] = []
    last_updated: Optional[str] = None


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
    vibration_analysis: Optional[str] = None
    thermal_analysis: Optional[str] = None
    lubrication_analysis: Optional[str] = None
    typical_failure_mode: Optional[str] = None
    risk_assessment: Optional[str] = None
    mechanical_cause: Optional[str] = None


class ElectricalDiagnosisRequest(BaseModel):
    symptoms: str
    equipment_type: Optional[str] = None
    machine_id: Optional[str] = None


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


class SafetyResult(BaseModel):
    risk_level: str = "Low"
    hazards_identified: List[str] = []
    compliance_violations: List[str] = []
    safety_warnings: List[str] = []
    recommended_actions: List[str] = []
    confidence: float = 0.0


class MaintenanceResult(BaseModel):
    maintenance_type: str = "Scheduled"
    priority: str = "Medium"
    estimated_downtime: Optional[str] = None
    repair_steps: List[str] = []
    spare_parts: List[str] = []
    assigned_technician: Optional[str] = None
    confidence: float = 0.0


class ConsensusResult(BaseModel):
    primary_fault: str = "Unknown"
    severity: str = "Low"
    confidence: float = 0.0
    conflicting_opinions: List[str] = []
    supporting_evidence: List[str] = []
    agent_agreement_score: float = 0.0
    final_recommendation: str = ""


class VisionResult(BaseModel):
    equipment_type: str = "Unknown Equipment"
    components: List[str] = []
    anomalies: List[str] = []
    damage_detected: List[str] = []
    confidence: float = 0.7
    summary: str = ""


class OCRResult(BaseModel):
    text: str = ""
    model_number: Optional[str] = None
    serial_number: Optional[str] = None
    voltage: Optional[str] = None
    labels: List[str] = []
    error_codes: List[str] = []
    confidence: float = 0.8


class VideoAnalysisResult(BaseModel):
    equipment_type: str = "Unknown"
    components: List[str] = []
    anomalies: List[str] = []
    timeline: List[Dict[str, Any]] = []
    abnormal_behaviors: List[str] = []
    fault_events: List[str] = []
    confidence: float = 0.7
    summary: str = ""


class RetrievalResult(BaseModel):
    documents: List[str] = []
    sources: List[str] = []
    confidence: float = 0.0
    chunk_ids: List[str] = []


class MachineMemoryResult(BaseModel):
    machine_id: Optional[str] = None
    historical_issues: List[str] = []
    previous_repairs: List[str] = []
    maintenance_history: List[str] = []
    component_failure_patterns: List[str] = []
    confidence: float = 0.0
    expert_summary: Optional[str] = None

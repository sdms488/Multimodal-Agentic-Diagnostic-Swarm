import json
import logging
import time
from typing import Any, Dict, List, Optional

from langgraph.graph import StateGraph, END
from pydantic import BaseModel, Field

from app.agents.base import BaseAgent, node_factory
from app.agents.consensus_agent import ConsensusAgent
from app.agents.report_agent import ReportAgent
from app.agents.ocr_agent import OCRAgent
from app.agents.video_agent import VideoAgent
from app.agents.vision_agent import VisionAgent
from app.agents.retrieval_agent import RetrievalAgent
from app.agents.machine_memory_agent import MachineMemoryAgent
from app.agents.mechanical_agent import MechanicalAgent
from app.agents.electrical_agent import ElectricalAgent
from app.agents.safety_agent import SafetyAgent
from app.agents.maintenance_agent import MaintenanceAgent
from app.services.gemini import GeminiService
from app.models.schemas import (
    ReportData,
    SwarmDiagnosisResponse,
    SwarmState,
)

logger = logging.getLogger(__name__)


class DiagnosticState(BaseModel):
    model_config = {"arbitrary_types_allowed": True}

    query: str = ""
    machine_id: Optional[str] = None
    image_paths: List[str] = []
    video_paths: List[str] = []
    top_k: Optional[int] = None

    vision_result: Optional[Any] = None
    ocr_result: Optional[Any] = None
    video_result: Optional[Any] = None
    retrieval_result: Optional[Any] = None
    memory_result: Optional[Any] = None

    mechanical_result: Optional[Any] = None
    electrical_result: Optional[Any] = None
    safety_result: Optional[Any] = None
    maintenance_result: Optional[Any] = None

    consensus_data: Dict[str, Any] = Field(default_factory=dict)
    report_data: Dict[str, Any] = Field(default_factory=dict)

    errors: List[str] = Field(default_factory=list)
    agents_invoked: List[str] = Field(default_factory=list)
    processing_start: float = Field(default_factory=time.perf_counter)

    machine_data: Dict[str, Any] = Field(default_factory=dict)
    maintenance_data: List[Dict[str, Any]] = Field(default_factory=list)
    timeline_data: List[Dict[str, Any]] = Field(default_factory=list)
    image_paths: List[str] = []


class SupervisorAgent(BaseAgent):
    def analyze(self, state: DiagnosticState) -> Dict[str, Any]:
        elapsed = round(time.perf_counter() - state.processing_start, 3)
        logger.info(
            "Supervisor initialized query='%s' machine='%s' elapsed=%ss",
            state.query,
            state.machine_id,
            elapsed,
        )

        machine_data = {}
        maintenance_data = []
        timeline_data = []

        if state.machine_id:
            try:
                from app.services.machine_repository import get_machine
                machine_data = get_machine(state.machine_id) or {}
            except Exception as exc:
                logger.warning("Failed to load machine data: %s", exc)

            try:
                from app.services.maintenance_service import get_maintenance_records
                maintenance_data = get_maintenance_records(state.machine_id)
            except Exception as exc:
                logger.warning("Failed to load maintenance data: %s", exc)

            try:
                from app.models.database import Session, Diagnosis, MaintenanceRecord
                db = Session()
                try:
                    diagnoses = (
                        db.query(Diagnosis)
                        .filter(Diagnosis.machine_id == state.machine_id)
                        .order_by(Diagnosis.created_at.desc())
                        .limit(20)
                        .all()
                    )
                    for d in diagnoses:
                        timeline_data.append({
                            "created_at": d.created_at.isoformat() if d.created_at else "",
                            "event_type": "diagnosis",
                            "description": (d.diagnosis or "")[:200],
                        })
                    records = (
                        db.query(MaintenanceRecord)
                        .filter(MaintenanceRecord.machine_id == state.machine_id)
                        .order_by(MaintenanceRecord.created_at.desc())
                        .limit(20)
                        .all()
                    )
                    for m in records:
                        timeline_data.append({
                            "created_at": m.created_at.isoformat() if m.created_at else "",
                            "event_type": m.maintenance_type,
                            "description": m.description or "",
                        })
                finally:
                    db.close()
            except Exception as exc:
                logger.warning("Failed to build timeline: %s", exc)

        return {
            "query": state.query,
            "machine_id": state.machine_id,
            "image_paths": state.image_paths,
            "video_paths": state.video_paths,
            "top_k": state.top_k,
            "machine_data": machine_data,
            "maintenance_data": maintenance_data,
            "timeline_data": timeline_data,
        }


class DiagnosticGraph:
    def __init__(
        self,
        gemini: Optional[GeminiService] = None,
        vision: Optional[VisionAgent] = None,
        ocr: Optional[OCRAgent] = None,
        video: Optional[VideoAgent] = None,
        retrieval: Optional[RetrievalAgent] = None,
        memory: Optional[MachineMemoryAgent] = None,
        mechanical: Optional[MechanicalAgent] = None,
        electrical: Optional[ElectricalAgent] = None,
        safety: Optional[SafetyAgent] = None,
        maintenance: Optional[MaintenanceAgent] = None,
        consensus: Optional[ConsensusAgent] = None,
        report: Optional[ReportAgent] = None,
    ):
        self.gemini = gemini or GeminiService()

        self.vision = vision or VisionAgent(gemini=self.gemini)
        self.ocr = ocr or OCRAgent(gemini=self.gemini)
        self.video = video or VideoAgent(gemini=self.gemini)
        self.retrieval = retrieval or RetrievalAgent(gemini=self.gemini)
        self.memory = memory or MachineMemoryAgent(gemini=self.gemini)
        self.mechanical = mechanical or MechanicalAgent(gemini=self.gemini)
        self.electrical = electrical or ElectricalAgent(gemini=self.gemini)
        self.safety = safety or SafetyAgent(gemini=self.gemini)
        self.maintenance = maintenance or MaintenanceAgent(gemini=self.gemini)
        self.consensus = consensus or ConsensusAgent(gemini=self.gemini)
        self.report = report or ReportAgent(gemini=self.gemini)

        self.supervisor = SupervisorAgent(gemini=self.gemini)

        self.builder = StateGraph(DiagnosticState)
        self._register_nodes()
        self._build()
        self.graph = self.builder.compile()

    def _register_nodes(self):
        b = self.builder
        b.add_node("supervisor", node_factory(self.supervisor, "supervisor", ""))
        b.add_node("vision", node_factory(self.vision, "vision", "vision_result"))
        b.add_node("ocr", node_factory(self.ocr, "ocr", "ocr_result"))
        b.add_node("video", node_factory(self.video, "video", "video_result"))
        b.add_node("retrieval", node_factory(self.retrieval, "retrieval", "retrieval_result"))
        b.add_node("memory", node_factory(self.memory, "memory", "memory_result"))
        b.add_node("mechanical", node_factory(self.mechanical, "mechanical", "mechanical_result"))
        b.add_node("electrical", node_factory(self.electrical, "electrical", "electrical_result"))
        b.add_node("safety", node_factory(self.safety, "safety", "safety_result"))
        b.add_node("maintenance", node_factory(self.maintenance, "maintenance", "maintenance_result"))
        b.add_node("consensus", node_factory(self.consensus, "consensus", "consensus_data"))
        b.add_node("report", node_factory(self.report, "report", "report_data"))

    def _build(self):
        b = self.builder
        b.set_entry_point("supervisor")

        for tier1 in ("vision", "ocr", "video", "retrieval", "memory"):
            b.add_edge("supervisor", tier1)

        for tier1 in ("vision", "ocr", "video", "retrieval", "memory"):
            for tier2 in ("mechanical", "electrical", "safety", "maintenance"):
                b.add_edge(tier1, tier2)

        for tier2 in ("mechanical", "electrical", "safety", "maintenance"):
            b.add_edge(tier2, "consensus")

        b.add_edge("consensus", "report")
        b.add_edge("report", END)

    def run(
        self,
        query: str,
        machine_id: Optional[str] = None,
        image_paths: Optional[List[str]] = None,
        video_paths: Optional[List[str]] = None,
        top_k: Optional[int] = None,
    ) -> SwarmDiagnosisResponse:
        initial = DiagnosticState(
            query=query,
            machine_id=machine_id,
            image_paths=image_paths or [],
            video_paths=video_paths or [],
            top_k=top_k,
            processing_start=time.perf_counter(),
        )
        final_state = self.graph.invoke(initial)
        consensus = final_state.get("consensus_data", {})
        if hasattr(consensus, "model_dump"):
            consensus = consensus.model_dump()
        response = SwarmDiagnosisResponse(**consensus)
        report = final_state.get("report_data", {})
        if hasattr(report, "model_dump"):
            report = report.model_dump()
        if report:
            response.report = ReportData(**report)
        return response

    def stream(self, query: str, **kwargs):
        initial = DiagnosticState(
            query=query,
            machine_id=kwargs.get("machine_id"),
            image_paths=kwargs.get("image_paths") or [],
            video_paths=kwargs.get("video_paths") or [],
            top_k=kwargs.get("top_k"),
            processing_start=time.perf_counter(),
        )
        yield from self.graph.stream(initial)

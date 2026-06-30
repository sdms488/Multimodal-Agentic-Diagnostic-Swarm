import json
import logging
import time
from typing import Any, Dict, List, Optional

from app.agents.base import BaseAgent
from app.models.schemas import (
    AgentVote,
    ReportData,
    SwarmDiagnosisResponse,
    SwarmState,
)

from app.schemas import ConsensusResult


class ConsensusAgent(BaseAgent):
    def analyze(self, state: Any) -> SwarmDiagnosisResponse:
        mechanical = getattr(state, "mechanical_result", None)
        electrical = getattr(state, "electrical_result", None)
        safety = getattr(state, "safety_result", None)
        maintenance = getattr(state, "maintenance_result", None)
        vision = getattr(state, "vision_result", None)
        agents_invoked = getattr(state, "agents_invoked", []) or []
        processing_start = getattr(state, "processing_start", time.perf_counter())

        context = self._build_context(mechanical, electrical, safety, maintenance, vision)

        consensus_data = self._synthesize(context)

        votes = self._build_votes(mechanical, electrical)

        primary = consensus_data.get("primary_fault", "No conclusive diagnosis")
        severity = consensus_data.get("severity")
        confidence = float(consensus_data.get("confidence", 0.0))
        repair_steps = consensus_data.get("repair_steps", [])
        warnings_list = consensus_data.get("warnings", [])

        if not severity and mechanical and hasattr(mechanical, "severity"):
            severity = mechanical.severity
        if not repair_steps and mechanical and hasattr(mechanical, "recommended_actions"):
            repair_steps = mechanical.recommended_actions

        consensus_reached = primary != "No conclusive diagnosis" and confidence >= 0.5

        elapsed = round(time.perf_counter() - processing_start, 3)

        swarm_state = SwarmState(
            stage="completed",
            agents_invoked=agents_invoked,
            agent_votes=votes,
            consensus_reached=consensus_reached,
            final_verdict=primary,
        )

        response = SwarmDiagnosisResponse(
            diagnosis=primary,
            diagnosis_id=None,
            equipment=getattr(vision, "equipment_type", None) if vision else None,
            fault=primary if primary != "No conclusive diagnosis" else None,
            confidence=confidence,
            severity=severity,
            repair_steps=repair_steps,
            tools_required=[],
            warnings=warnings_list,
            agent_votes=[v.model_dump() for v in votes],
            swarm_state=swarm_state,
            processing_time=elapsed,
        )

        return response

    def _build_context(self, mechanical, electrical, safety, maintenance, vision) -> str:
        parts = []
        if mechanical:
            parts.append(
                f"MECHANICAL: fault={getattr(mechanical, 'fault_type', 'Unknown')}, "
                f"severity={getattr(mechanical, 'severity', 'Unknown')}, "
                f"confidence={getattr(mechanical, 'confidence', 0.0):.2f}"
            )
        if electrical:
            parts.append(
                f"ELECTRICAL: fault={getattr(electrical, 'fault_type', 'Unknown')}, "
                f"severity={getattr(electrical, 'severity', 'Unknown')}, "
                f"confidence={getattr(electrical, 'confidence', 0.0):.2f}"
            )
        if safety:
            parts.append(f"SAFETY: risk={getattr(safety, 'risk_level', 'Unknown')}")
        if maintenance:
            parts.append(f"MAINTENANCE: type={getattr(maintenance, 'maintenance_type', 'Unknown')}")
        if vision:
            parts.append(f"VISION: equipment={getattr(vision, 'equipment_type', 'Unknown')}, confidence={getattr(vision, 'confidence', 0.0):.2f}")
        return "\n".join(parts) if parts else "No assessments available"

    def _synthesize(self, context: str) -> dict:
        prompt = (
            "You are a chief diagnostic engineer synthesizing multi-domain equipment assessments. "
            "Given the assessment summaries below, determine the final primary fault, severity, confidence, "
            "and consolidated recommendations. Return ONLY valid JSON:\n\n"
            "{\n"
            '  "primary_fault": "<short snake_case category>",\n'
            '  "severity": "<Low|Medium|High|Critical>",\n'
            '  "confidence": <0.0-1.0>,\n'
            '  "repair_steps": ["<step>"],\n'
            '  "warnings": ["<warning>"]\n'
            "}\n\n"
            f"ASSESSMENTS:\n{context}\n\n"
            "Rules:\n"
            "- primary_fault should be the most specific fault supported by the assessments\n"
            "- confidence should reflect cross-domain agreement\n"
            "- Merge repair_steps from all relevant domains, removing duplicates\n"
            "- Warnings should be specific to the final diagnosis"
        )

        try:
            response = self._call_gemini(prompt, model=self.gemini.pro_model)
            data = json.loads(response)
            return data if isinstance(data, dict) else {}
        except Exception as exc:
            logger.warning("Consensus synthesis failed: %s", exc)
            return {}

    def _build_votes(self, mechanical, electrical) -> List[AgentVote]:
        votes = []
        if mechanical and hasattr(mechanical, "fault_type") and mechanical.fault_type != "Unknown":
            votes.append(
                AgentVote(agent="mechanical", opinion=mechanical.fault_type, confidence=mechanical.confidence)
            )
        if electrical and hasattr(electrical, "fault_type") and electrical.fault_type != "Unknown":
            votes.append(
                AgentVote(agent="electrical", opinion=electrical.fault_type, confidence=electrical.confidence)
            )
        return votes

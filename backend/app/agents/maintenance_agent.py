import json
import logging
from typing import Any, Optional

from app.agents.base import BaseAgent
from app.schemas import MaintenanceResult


class MaintenanceAgent(BaseAgent):
    def analyze(self, state: Any) -> MaintenanceResult:
        mechanical = getattr(state, "mechanical_result", None)
        electrical = getattr(state, "electrical_result", None)
        safety = getattr(state, "safety_result", None)
        machine_id = getattr(state, "machine_id", None)

        mechanical_summary = ""
        electrical_summary = ""
        safety_summary = ""

        if mechanical:
            mechanical_summary = (
                f"Fault: {getattr(mechanical, 'fault_type', 'Unknown')}, "
                f"Severity: {getattr(mechanical, 'severity', 'Unknown')}, "
                f"Confidence: {getattr(mechanical, 'confidence', 0.0):.0%}, "
                f"Components: {', '.join(getattr(mechanical, 'affected_components', []))}, "
                f"Actions: {'; '.join(getattr(mechanical, 'recommended_actions', [])[:4])}"
            )

        if electrical:
            electrical_summary = (
                f"Fault: {getattr(electrical, 'fault_type', 'Unknown')}, "
                f"Severity: {getattr(electrical, 'severity', 'Unknown')}, "
                f"Confidence: {getattr(electrical, 'confidence', 0.0):.0%}, "
                f"Components: {', '.join(getattr(electrical, 'affected_components', []))}, "
                f"Actions: {'; '.join(getattr(electrical, 'recommended_actions', [])[:4])}"
            )

        if safety:
            safety_summary = (
                f"Risk Level: {getattr(safety, 'risk_level', 'Unknown')}, "
                f"Warnings: {'; '.join(getattr(safety, 'safety_warnings', []))}, "
                f"Actions: {'; '.join(getattr(safety, 'recommended_actions', [])[:3])}"
            )

        data = self._reason(mechanical_summary, electrical_summary, safety_summary, machine_id)

        return MaintenanceResult(
            maintenance_type=data.get("maintenance_type", "Corrective"),
            priority=data.get("priority", "Medium"),
            estimated_downtime=data.get("estimated_downtime", "Unknown"),
            repair_steps=data.get("repair_steps", [])[:6],
            spare_parts=data.get("spare_parts", []),
            assigned_technician=data.get("assigned_technician"),
            confidence=float(data.get("confidence", 0.0)),
        )

    def _reason(self, mechanical_summary: str, electrical_summary: str, safety_summary: str, machine_id: Optional[str]) -> dict:
        prompt = (
            "You are a maintenance planning expert for industrial equipment. "
            "Given the following fault assessments, create a dynamic maintenance plan. "
            "Return ONLY valid JSON (no markdown, no explanations):\n\n"
            "{\n"
            '  "maintenance_type": "<Corrective|Preventive|Predictive|Emergency>",\n'
            '  "priority": "<Low|Medium|High|Critical>",\n'
            '  "estimated_downtime": "<short natural language estimate e.g. 4-8 hours, 1-2 days, 1-2 weeks>",\n'
            '  "repair_steps": ["<step 1>", "<step 2>", "<step 3>", "<step 4>", "<step 5>", "<step 6>"],\n'
            '  "spare_parts": ["<part 1>", "<part 2>", "<part 3>"],\n'
            '  "assigned_technician": "<role or null>",\n'
            '  "confidence": <0.0-1.0>\n'
            "}\n\n"
            "Rules:\n"
            "- Use Corrective for active faults, Preventive for planned, Predictive if data supports, Emergency if Critical\n"
            "- repair_steps max 6 items, ordered by execution sequence\n"
            "- spare_parts should be specific, not generic\n"
            "- assigned_technician should be a role like 'On-call maintenance engineer', 'Electrical specialist', etc.\n"
            "- estimated_downtime should be realistic for the described faults\n"
            "- If machine_id is provided, personalize the technician assignment"
        )

        context_parts = []
        if mechanical_summary:
            context_parts.append(f"MECHANICAL FAULT ASSESSMENT:\n{mechanical_summary}")
        if electrical_summary:
            context_parts.append(f"ELECTRICAL FAULT ASSESSMENT:\n{electrical_summary}")
        if safety_summary:
            context_parts.append(f"SAFETY ASSESSMENT:\n{safety_summary}")
        if machine_id:
            context_parts.append(f"MACHINE ID: {machine_id}")

        full_prompt = prompt + "\n\n" + "\n\n".join(context_parts)

        try:
            response = self._call_gemini(full_prompt, model=self.gemini.pro_model)
            data = json.loads(response)
            return data if isinstance(data, dict) else {}
        except Exception as exc:
            logger.warning("Maintenance reasoning failed: %s", exc)
            return {}

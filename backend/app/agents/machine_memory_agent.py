import json
import logging
from typing import Any, List, Optional

from app.agents.base import BaseAgent
from app.models.database import Diagnosis, MaintenanceRecord, Session
from app.schemas import MachineMemoryResult


class MachineMemoryAgent(BaseAgent):
    def analyze(self, state: Any) -> MachineMemoryResult:
        machine_id = getattr(state, "machine_id", None)
        if not machine_id:
            return MachineMemoryResult(
                machine_id=None,
                historical_issues=[],
                previous_repairs=[],
                maintenance_history=[],
                component_failure_patterns=[],
                confidence=0.0,
                expert_summary=None,
            )

        historical_issues: List[str] = []
        previous_repairs: List[str] = []
        maintenance_history: List[str] = []
        patterns: List[str] = []

        db = Session()
        try:
            diagnoses = (
                db.query(Diagnosis)
                .filter(Diagnosis.machine_id == machine_id)
                .order_by(Diagnosis.created_at.desc())
                .limit(10)
                .all()
            )

            for d in diagnoses:
                historical_issues.append(d.diagnosis[:200] if d.diagnosis else "")
                if d.evidence:
                    for ev in d.evidence[:3]:
                        patterns.append(str(ev)[:100])

            maint_records = (
                db.query(MaintenanceRecord)
                .filter(MaintenanceRecord.machine_id == machine_id)
                .order_by(MaintenanceRecord.created_at.desc())
                .limit(20)
                .all()
            )

            for m in maint_records:
                previous_repairs.append(f"{m.maintenance_type}: {m.description or ''}")
                if m.status == "completed":
                    maintenance_history.append(f"Completed: {m.maintenance_type}")
        finally:
            db.close()

        expert_summary = self._generate_expert_summary(machine_id, historical_issues, previous_repairs)
        confidence_data = self._assess_confidence(historical_issues, maintenance_history)

        return MachineMemoryResult(
            machine_id=machine_id,
            historical_issues=[i for i in historical_issues if i],
            previous_repairs=[r for r in previous_repairs if r],
            maintenance_history=maintenance_history,
            component_failure_patterns=patterns,
            confidence=confidence_data.get("confidence", 0.0),
            expert_summary=expert_summary,
        )

    def _generate_expert_summary(self, machine_id: str, historical_issues: List[str], repairs: List[str]) -> Optional[str]:
        if not historical_issues and not repairs:
            return None

        context = ""
        if historical_issues:
            context += "Past diagnoses:\n" + "\n".join(f"- {issue}" for issue in historical_issues[:5]) + "\n"
        if repairs:
            context += "Past repairs:\n" + "\n".join(f"- {repair}" for repair in repairs[:5])

        prompt = (
            f"You are a maintenance historian for machine {machine_id}. "
            f"Given its recorded history below, provide a concise 2-sentence expert summary "
            f"identifying dominant failure patterns and recommended proactive measures.\n\n"
            f"{context}"
        )
        try:
            return self._call_gemini(prompt, model=self.gemini.flash_model)
        except Exception as exc:
            logger.warning("Expert summary generation failed: %s", exc)
            return None

    def _assess_confidence(self, historical_issues: List[str], maintenance_history: List[str]) -> dict:
        prompt = (
            "You are a data quality assessor for industrial maintenance records. "
            "Given the historical issue count and maintenance activity below, assess the reliability of the memory profile. "
            "Return ONLY valid JSON:\n\n"
            "{\n"
            '  "confidence": <0.0-1.0>,\n'
            '  "reasoning": "<1 sentence>"\n'
            "}\n\n"
            f"Historical issues recorded: {len(historical_issues)}\n"
            f"Maintenance records: {len(maintenance_history)}"
        )

        try:
            response = self._call_gemini(prompt, model=self.gemini.flash_model)
            data = json.loads(response)
            return data if isinstance(data, dict) else {}
        except Exception as exc:
            logger.warning("Confidence assessment failed: %s", exc)
            return {}

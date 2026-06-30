import json
import logging
from typing import Any, List

from app.agents.base import BaseAgent
from app.schemas import MechanicalResult, RetrievalResult


class MechanicalAgent(BaseAgent):
    def analyze(self, state: Any) -> MechanicalResult:
        retrieval_result = getattr(state, "retrieval_result", None)
        symptoms = getattr(state, "query", "") or ""

        retrieval_docs = retrieval_result.documents if retrieval_result and retrieval_result.documents else []

        data = self._reason(symptoms, retrieval_docs)

        return MechanicalResult(
            fault_type=data.get("fault_type", "Unknown"),
            severity=data.get("severity", "Low"),
            confidence=float(data.get("confidence", 0.0)),
            affected_components=data.get("affected_components", []),
            symptoms_identified=data.get("symptoms_identified", []),
            evidence=data.get("evidence", [])[:5],
            recommended_actions=data.get("recommended_actions", [])[:15],
            safety_warnings=data.get("safety_warnings", []),
            failure_mode_analysis=data.get("failure_mode_analysis"),
            estimated_remaining_life=data.get("estimated_remaining_life"),
            next_inspection_interval=data.get("next_inspection_interval"),
            risk_assessment=data.get("risk_assessment"),
        )

    def _reason(self, symptoms: str, retrieval_docs: List[str]) -> dict:
        context = ""
        if retrieval_docs:
            context = "\n\n".join(f"[Excerpt {i+1}]\n{doc}" for i, doc in enumerate(retrieval_docs[:5]))

        prompt = (
            "You are an expert mechanical engineer specializing in industrial equipment maintenance and failure analysis.\n\n"
            f"USER-REPORTED SYMPTOMS:\n{symptoms}\n\n"
            f"{'RETRIEVED MANUAL CONTEXT:' + chr(10) + context if context else 'No manual excerpts retrieved.'}\n\n"
            "Analyze all available information and return ONLY valid JSON (no markdown, no explanations):\n"
            "{\n"
            '  "fault_type": "<short snake_case category like bearing_failure, gear_wear, shaft_misalignment, belt_damage, lubrication_issues, excessive_vibration, hydraulic_leakage, seal_failure, rotor_imbalance, overheating, or other>",\n'
            '  "severity": "<Low|Medium|High|Critical>",\n'
            '  "confidence": <0.0-1.0>,\n'
            '  "affected_components": ["<component1>", "<component2>"],\n'
            '  "symptoms_identified": ["<observed symptom>"],\n'
            '  "evidence": ["<specific evidence from retrieval or reasoning>"],\n'
            '  "recommended_actions": ["<concrete maintenance action>"],\n'
            '  "safety_warnings": ["<safety warning>"],\n'
            '  "estimated_remaining_life": "<e.g. Hours to 1 day, 2-7 days, 1-4 weeks, 1-3 months, Unknown>",\n'
            '  "next_inspection_interval": "<e.g. Immediate, Within 48 hours, Within 2 weeks, Next scheduled maintenance, As needed>",\n'
            '  "risk_assessment": "<HIGH|ELEVATED|MODERATE|LOW RISK - description>",\n'
            '  "failure_mode_analysis": "<1-2 sentence explanation of failure mechanism>"\n'
            "}\n\n"
            "Rules:\n"
            "- fault_type must be snake_case\n"
            "- Be specific and technical\n"
            "- recommended_actions max 15 items\n"
            "- If information is insufficient, set confidence low and mark fault_type as unknown_fault"
        )

        try:
            response = self._call_gemini(prompt, model=self.gemini.pro_model)
            data = json.loads(response)
            return data if isinstance(data, dict) else {}
        except Exception as exc:
            logger.warning("Mechanical reasoning failed: %s", exc)
            return {}

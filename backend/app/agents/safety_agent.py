import json
import logging
from typing import Any, Optional

from app.agents.base import BaseAgent
from app.schemas import SafetyResult


class SafetyAgent(BaseAgent):
    def analyze(self, state: Any) -> SafetyResult:
        mechanical = getattr(state, "mechanical_result", None)
        electrical = getattr(state, "electrical_result", None)

        mechanical_summary = ""
        electrical_summary = ""

        if mechanical:
            mechanical_summary = (
                f"Fault: {getattr(mechanical, 'fault_type', 'Unknown')}, "
                f"Severity: {getattr(mechanical, 'severity', 'Unknown')}, "
                f"Warnings: {'; '.join(getattr(mechanical, 'safety_warnings', []))}"
            )

        if electrical:
            electrical_summary = (
                f"Fault: {getattr(electrical, 'fault_type', 'Unknown')}, "
                f"Severity: {getattr(electrical, 'severity', 'Unknown')}, "
                f"Risk Level: {getattr(electrical, 'risk_level', 'Unknown')}, "
                f"Warnings: {'; '.join(getattr(electrical, 'safety_warnings', []))}"
            )

        data = self._reason(mechanical_summary, electrical_summary)

        return SafetyResult(
            risk_level=data.get("risk_level", "Low"),
            hazards_identified=data.get("hazards_identified", []),
            compliance_violations=data.get("compliance_violations", []),
            safety_warnings=data.get("safety_warnings", []),
            recommended_actions=data.get("recommended_actions", [])[:5],
            confidence=float(data.get("confidence", 0.0)),
        )

    def _reason(self, mechanical_summary: str, electrical_summary: str) -> dict:
        prompt = (
            "You are a workplace safety expert specializing in industrial equipment. "
            "Given the following mechanical and electrical fault assessments, perform a dynamic safety evaluation. "
            "Return ONLY valid JSON (no markdown, no explanations):\n\n"
            "{\n"
            '  "risk_level": "<Low|Medium|High|Critical>",\n'
            '  "hazards_identified": ["<specific hazard>"],\n'
            '  "compliance_violations": ["<potential regulatory violation>"],\n'
            '  "safety_warnings": ["<actionable safety warning>"],\n'
            '  "recommended_actions": ["<safety recommendation>"],\n'
            '  "confidence": <0.0-1.0>\n'
            "}\n\n"
            "Guidelines:\n"
            "- Base all assessments on the provided mechanical and electrical summaries\n"
            "- hazards_identified and compliance_violations max 5 items each\n"
            "- Be specific to the actual faults described, not generic\n"
            "- If no data provided, return empty lists and Low risk"
        )

        context_parts = []
        if mechanical_summary:
            context_parts.append(f"MECHANICAL ASSESSMENT:\n{mechanical_summary}")
        if electrical_summary:
            context_parts.append(f"ELECTRICAL ASSESSMENT:\n{electrical_summary}")

        full_prompt = prompt + "\n\n" + "\n\n".join(context_parts) if context_parts else prompt

        try:
            response = self._call_gemini(full_prompt, model=self.gemini.pro_model)
            data = json.loads(response)
            return data if isinstance(data, dict) else {}
        except Exception as exc:
            logger.warning("Safety reasoning failed: %s", exc)
            return {}

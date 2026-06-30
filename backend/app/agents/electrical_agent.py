import json
import logging
from typing import Any, List

from app.agents.base import BaseAgent
from app.schemas import ElectricalResult, RetrievalResult


class ElectricalAgent(BaseAgent):
    def analyze(self, state: Any) -> ElectricalResult:
        retrieval_result = getattr(state, "retrieval_result", None)
        symptoms = getattr(state, "query", "") or ""

        retrieval_docs = retrieval_result.documents if retrieval_result and retrieval_result.documents else []

        data = self._reason(symptoms, retrieval_docs)

        return ElectricalResult(
            fault_type=data.get("fault_type", "Unknown"),
            severity=data.get("severity", "Low"),
            confidence=float(data.get("confidence", 0.0)),
            affected_components=data.get("affected_components", []),
            symptoms_identified=data.get("symptoms_identified", []),
            evidence=data.get("evidence", [])[:5],
            recommended_actions=data.get("recommended_actions", [])[:15],
            safety_warnings=data.get("safety_warnings", []),
            estimated_time_to_failure=data.get("estimated_time_to_failure"),
            voltage_analysis=data.get("voltage_analysis"),
            insulation_analysis=data.get("insulation_analysis"),
            connectivity_analysis=data.get("connectivity_analysis"),
            expert_analysis=data.get("expert_analysis"),
        )

    def _reason(self, symptoms: str, retrieval_docs: List[str]) -> dict:
        context = ""
        if retrieval_docs:
            context = "\n\n".join(f"[Excerpt {i+1}]\n{doc}" for i, doc in enumerate(retrieval_docs[:5]))

        prompt = (
            "You are an expert electrical engineer specializing in industrial electrical systems and failure diagnostics.\n\n"
            f"USER-REPORTED SYMPTOMS:\n{symptoms}\n\n"
            f"{'RETRIEVED MANUAL CONTEXT:' + chr(10) + context if context else 'No manual excerpts retrieved.'}\n\n"
            "Analyze all available information and return ONLY valid JSON (no markdown, no explanations):\n"
            "{\n"
            '  "fault_type": "<short snake_case category like overcurrent, motor_winding_failure, ground_fault, voltage_fluctuation, loose_connection, VFD_failure, phase_imbalance, cable_damage, transformer_overheating, short_circuit, sensor_malfunction, PLC_communication_failure, power_supply_failure, insulation_breakdown, capacitor_failure, relay_contactor_failure, lightning_surge, harmonic_distortion, or other>",\n'
            '  "severity": "<Low|Medium|High|Critical>",\n'
            '  "confidence": <0.0-1.0>,\n'
            '  "affected_components": ["<component1>", "<component2>"],\n'
            '  "symptoms_identified": ["<observed symptom>"],\n'
            '  "evidence": ["<specific evidence from retrieval or reasoning>"],\n'
            '  "recommended_actions": ["<concrete maintenance action>"],\n'
            '  "safety_warnings": ["<safety warning>"],\n'
            '  "estimated_time_to_failure": "<e.g. Immediate (hours to 1 day), 2-7 days, 2-8 weeks, Available for next scheduled maintenance>",\n'
            '  "voltage_analysis": "<analysis text or null if not voltage related>",\n'
            '  "insulation_analysis": "<analysis text or null if not insulation related>",\n'
            '  "connectivity_analysis": "<analysis text or null if not connectivity related>",\n'
            '  "expert_analysis": "<2-3 sentence expert assessment>"\n'
            "}\n\n"
            "Rules:\n"
            "- fault_type must be snake_case\n"
            "- Be specific and technical\n"
            "- recommended_actions max 15 items\n"
            "- Include voltage_analysis only for phase_imbalance, voltage_fluctuation, power_supply_failure\n"
            "- Include insulation_analysis only for ground_fault, insulation_breakdown\n"
            "- Include connectivity_analysis only for loose_connection, PLC_communication_failure, relay_contactor_failure\n"
            "- If information is insufficient, set confidence low and mark fault_type as unknown_fault"
        )

        try:
            response = self._call_gemini(prompt, model=self.gemini.pro_model)
            data = json.loads(response)
            return data if isinstance(data, dict) else {}
        except Exception as exc:
            logger.warning("Electrical reasoning failed: %s", exc)
            return {}

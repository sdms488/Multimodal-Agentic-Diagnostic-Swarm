import json
import logging
from typing import Any, Optional

from app.agents.base import BaseAgent
from app.schemas import VisionResult


class VisionAgent(BaseAgent):
    def analyze(self, state: Any) -> Optional[VisionResult]:
        image_paths = getattr(state, "image_paths", []) or []
        if not image_paths:
            return None

        user_query = getattr(state, "query", None)
        results = []
        for path in image_paths:
            prompt = self._build_prompt(user_query)
            response = self.gemini.ask_with_image(prompt, path, model=self.gemini.flash_model)
            results.append(self._parse_response(response))

        return results[-1] if results else None

    def _build_prompt(self, user_query: Optional[str]) -> str:
        prompt = """You are an expert industrial equipment inspector. Analyze this image and return ONLY valid JSON.

Required JSON structure:
{
  "equipment_type": "<string>",
  "components": ["<component1>", "<component2>"],
  "anomalies": ["<anomaly1>", "<anomaly2>"],
  "damage_detected": ["<damage1>", "<damage2>"],
  "confidence": <0.0-1.0>,
  "summary": "<2-3 sentence summary>"
}

Identify:
- Equipment type (pump, motor, compressor, gearbox, bearing, etc.)
- Visible components
- Any visible damage, wear, corrosion, leaks, loose connections, missing parts
- Overall condition assessment
"""
        if user_query:
            prompt += f"\n\nUser context: {user_query}"
        return prompt

    def _parse_response(self, response: str) -> VisionResult:
        try:
            data = json.loads(response)
            if not isinstance(data, dict):
                raise ValueError("Response is not a JSON object")
            return VisionResult(
                equipment_type=data.get("equipment_type", "Unknown Equipment"),
                components=data.get("components", []),
                anomalies=data.get("anomalies", []),
                damage_detected=data.get("damage_detected", []),
                confidence=float(data.get("confidence", 0.7)),
                summary=data.get("summary", response[:200] if response else ""),
            )
        except (json.JSONDecodeError, ValueError):
            return self._repair_response(response)

    def _repair_response(self, response: str) -> VisionResult:
        try:
            repair_prompt = (
                "The previous image analysis response was not valid JSON. "
                "Re-analyze the image description and return ONLY valid JSON matching this schema:\n\n"
                "{\n"
                '  "equipment_type": "<string>",\n'
                '  "components": ["<component1>", "<component2>"],\n'
                '  "anomalies": ["<anomaly1>", "<anomaly2>"],\n'
                '  "damage_detected": ["<damage1>", "<damage2>"],\n'
                '  "confidence": <0.0-1.0>,\n'
                '  "summary": "<2-3 sentence summary>"\n'
                "}\n\n"
                f"Raw response:\n{response}"
            )
            repaired = self._call_gemini(repair_prompt, model=self.gemini.flash_model)
            data = json.loads(repaired)
            if not isinstance(data, dict):
                raise ValueError("Repair response is not a JSON object")
            return VisionResult(
                equipment_type=data.get("equipment_type", "Unknown Equipment"),
                components=data.get("components", []),
                anomalies=data.get("anomalies", []),
                damage_detected=data.get("damage_detected", []),
                confidence=float(data.get("confidence", 0.7)),
                summary=data.get("summary", response[:200] if response else ""),
            )
        except Exception as exc:
            logger.warning("Vision repair failed: %s", exc)
            return VisionResult(
                equipment_type="Unknown Equipment",
                components=[],
                anomalies=[],
                damage_detected=[],
                confidence=0.0,
                summary=response[:200] if response else "",
            )

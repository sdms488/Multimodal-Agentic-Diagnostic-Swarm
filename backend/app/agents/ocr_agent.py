import json
import logging
import os
from typing import Any, Optional

from app.agents.base import BaseAgent
from app.schemas import OCRResult
from app.services.gemini import GeminiService


class OCRAgent(BaseAgent):
    def __init__(self, gemini: Optional[GeminiService] = None, vision_api_key: Optional[str] = None):
        super().__init__(gemini=gemini)
        self.vision_api_key = vision_api_key or os.getenv("GOOGLE_VISION_API_KEY")

    def analyze(self, state: Any) -> Optional[OCRResult]:
        image_paths = getattr(state, "image_paths", []) or []
        if not image_paths:
            return None

        user_query = getattr(state, "query", None)
        prompt = self._build_prompt(user_query)
        response = self.gemini.ask_with_image(prompt, image_paths[0], model=self.gemini.flash_model)
        return self._parse_response(response)

    def _build_prompt(self, user_query: Optional[str]) -> str:
        prompt = """Extract ALL visible text from this image. Return ONLY valid JSON.

Required JSON structure:
{
  "text": "<all extracted text>",
  "model_number": "<model/sn/model number if visible>",
  "serial_number": "<serial number if visible>",
  "voltage": "<voltage specification if visible>",
  "labels": ["<label1>", "<label2>"],
  "error_codes": ["<code1>", "<code2>"],
  "confidence": <0.0-1.0>
}

Extract:
- All readable text, numbers, labels
- Model numbers (often labeled "Model", "M/N", "MODEL")
- Serial numbers (labeled "Serial", "S/N", "SERIAL")
- Voltage ratings (e.g., "220V", "380V", "440V")
- Error codes, fault codes, alarm codes
- Nameplate information
"""
        if user_query:
            prompt += f"\n\nFocus on: {user_query}"
        return prompt

    def _parse_response(self, response: str) -> OCRResult:
        try:
            data = json.loads(response)
            return OCRResult(
                text=data.get("text", ""),
                model_number=data.get("model_number"),
                serial_number=data.get("serial_number"),
                voltage=data.get("voltage"),
                labels=data.get("labels", []),
                error_codes=data.get("error_codes", []),
                confidence=float(data.get("confidence", 0.0)),
            )
        except (json.JSONDecodeError, ValueError):
            return self._repair_response(response)

    def _repair_response(self, response: str) -> OCRResult:
        try:
            repair_prompt = (
                "The previous OCR response was not valid JSON. Extract the structured fields from the raw text below "
                "and return ONLY valid JSON matching this schema:\n\n"
                "{\n"
                '  "text": "<all extracted text>",\n'
                '  "model_number": "<model/sn/model number if visible or null>",\n'
                '  "serial_number": "<serial number if visible or null>",\n'
                '  "voltage": "<voltage specification if visible or null>",\n'
                '  "labels": ["<label1>", "<label2>"],\n'
                '  "error_codes": ["<code1>", "<code2>"],\n'
                '  "confidence": <0.0-1.0>\n'
                "}\n\n"
                f"Raw OCR text:\n{response}"
            )
            repaired = self._call_gemini(repair_prompt, model=self.gemini.flash_model)
            data = json.loads(repaired)
            return OCRResult(
                text=data.get("text", ""),
                model_number=data.get("model_number"),
                serial_number=data.get("serial_number"),
                voltage=data.get("voltage"),
                labels=data.get("labels", []),
                error_codes=data.get("error_codes", []),
                confidence=float(data.get("confidence", 0.0)),
            )
        except Exception as exc:
            logger.warning("OCR repair failed: %s", exc)
            return OCRResult(
                text=response,
                model_number=None,
                serial_number=None,
                voltage=None,
                labels=[],
                error_codes=[],
                confidence=0.0,
            )

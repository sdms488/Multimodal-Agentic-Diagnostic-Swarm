import json
import logging
from pathlib import Path
from typing import Any, Optional

from app.agents.base import BaseAgent
from app.config import get_settings
from app.schemas import VideoAnalysisResult


class VideoAgent(BaseAgent):
    def analyze(self, state: Any) -> Optional[VideoAnalysisResult]:
        video_paths = getattr(state, "video_paths", []) or []
        if not video_paths:
            return None

        user_query = getattr(state, "query", None)
        return self._analyze_file(video_paths[0], user_query)

    def _analyze_file(self, video_path: str, user_query: Optional[str]) -> VideoAnalysisResult:
        settings = get_settings()
        video_file = Path(video_path)
        if not video_file.exists():
            raise FileNotFoundError(f"Video not found: {video_path}")

        if video_file.stat().st_size > settings.MAX_VIDEO_SIZE_MB * 1024 * 1024:
            prompt = self._build_large_prompt(user_query)
        else:
            prompt = self._build_standard_prompt(user_query)

        response = self.gemini.ask_with_video(prompt, str(video_file), model=self.gemini.flash_model)
        return self._parse_response(response)

    def _build_large_prompt(self, user_query: Optional[str]) -> str:
        prompt = """Analyze this video for industrial equipment faults. Return ONLY valid JSON.

Required JSON structure:
{
  "equipment_type": "<string>",
  "components": ["<component1>"],
  "anomalies": ["<anomaly1>"],
  "timeline": [{"timestamp": "<t>", "event": "<description>"}],
  "abnormal_behaviors": ["<behavior1>"],
  "fault_events": ["<event1>"],
  "confidence": <0.0-1.0>,
  "summary": "<analysis summary>"
}

Focus on:
- Equipment type and visible components
- Unusual movements, vibrations, sounds
- Safety hazards and operational issues
"""
        if user_query:
            prompt += f"\n\nUser question: {user_query}"
        return prompt

    def _build_standard_prompt(self, user_query: Optional[str]) -> str:
        prompt = """Analyze this industrial equipment video. Return ONLY valid JSON.

Required JSON structure:
{
  "equipment_type": "<string>",
  "components": ["<component1>"],
  "anomalies": ["<anomaly1>"],
  "timeline": [{"timestamp": "<t>", "event": "<description>", "severity": "<level>"}],
  "abnormal_behaviors": ["<behavior1>"],
  "fault_events": ["<event1>"],
  "confidence": <0.0-1.0>,
  "summary": "<analysis summary>"
}

Identify:
- Equipment type and operating condition
- Any abnormal behaviors, vibrations, leaks
- Temporal fault events (when they occur)
- Safety concerns or hazards
"""
        if user_query:
            prompt += f"\n\nUser question: {user_query}"
        return prompt

    def _parse_response(self, response: str) -> VideoAnalysisResult:
        try:
            data = json.loads(response)
            if not isinstance(data, dict):
                raise ValueError("Response is not a JSON object")
            return VideoAnalysisResult(
                equipment_type=data.get("equipment_type", "Unknown"),
                components=data.get("components", []),
                anomalies=data.get("anomalies", []),
                timeline=data.get("timeline", []),
                abnormal_behaviors=data.get("abnormal_behaviors", []),
                fault_events=data.get("fault_events", []),
                confidence=float(data.get("confidence", 0.7)),
                summary=data.get("summary", response[:200] if response else ""),
            )
        except (json.JSONDecodeError, ValueError):
            return self._repair_response(response)

    def _repair_response(self, response: str) -> VideoAnalysisResult:
        try:
            repair_prompt = (
                "The previous video analysis response was not valid JSON. "
                "Re-analyze the video description and return ONLY valid JSON matching this schema:\n\n"
                "{\n"
                '  "equipment_type": "<string>",\n'
                '  "components": ["<component1>"],\n'
                '  "anomalies": ["<anomaly1>"],\n'
                '  "timeline": [{"timestamp": "<t>", "event": "<description>", "severity": "<level>"}],\n'
                '  "abnormal_behaviors": ["<behavior1>"],\n'
                '  "fault_events": ["<event1>"],\n'
                '  "confidence": <0.0-1.0>,\n'
                '  "summary": "<analysis summary>"\n'
                "}\n\n"
                f"Raw response:\n{response}"
            )
            repaired = self._call_gemini(repair_prompt, model=self.gemini.flash_model)
            data = json.loads(repaired)
            if not isinstance(data, dict):
                raise ValueError("Repair response is not a JSON object")
            return VideoAnalysisResult(
                equipment_type=data.get("equipment_type", "Unknown"),
                components=data.get("components", []),
                anomalies=data.get("anomalies", []),
                timeline=data.get("timeline", []),
                abnormal_behaviors=data.get("abnormal_behaviors", []),
                fault_events=data.get("fault_events", []),
                confidence=float(data.get("confidence", 0.7)),
                summary=data.get("summary", response[:200] if response else ""),
            )
        except Exception as exc:
            logger.warning("Video repair failed: %s", exc)
            return VideoAnalysisResult(
                equipment_type="Unknown",
                components=[],
                anomalies=[],
                timeline=[],
                abnormal_behaviors=[],
                fault_events=[],
                confidence=0.0,
                summary=response[:200] if response else "",
            )

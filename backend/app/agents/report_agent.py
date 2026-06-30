import json
import logging
from typing import Any, Dict, List, Optional

from app.agents.base import BaseAgent
from app.models.schemas import ReportData
from app.services.report_generator import PDFReportGenerator, CompanyBranding

logger = logging.getLogger(__name__)


class ReportAgent(BaseAgent):
    def analyze(self, state: Any) -> ReportData:
        consensus_data = getattr(state, "consensus_data", {}) or {}
        existing = getattr(state, "report_data", {}) or {}

        diagnosis_text = consensus_data.get("diagnosis", "Undiagnosed")
        severity = consensus_data.get("severity", "Unknown")
        confidence = consensus_data.get("confidence", 0.0)
        repair_steps = consensus_data.get("repair_steps", [])
        warnings = consensus_data.get("warnings", [])

        enhanced = self._enhance_report(diagnosis_text, severity, confidence, repair_steps, warnings)

        machine_data = getattr(state, "machine_data", {}) or {}
        maintenance_data = getattr(state, "maintenance_data", []) or []
        timeline_data = getattr(state, "timeline_data", []) or []
        image_paths = getattr(state, "image_paths", []) or []
        machine_image = image_paths[0] if image_paths else None

        branding = self._load_branding(consensus_data)

        try:
            generator = PDFReportGenerator(branding=branding)
            pdf_path = generator.generate(
                diagnosis_data={**consensus_data, "report": enhanced},
                machine_data=machine_data,
                maintenance_data=maintenance_data,
                timeline_data=timeline_data,
                references=consensus_data.get("references", []),
                machine_image_path=machine_image,
                company_logo_path=branding.logo_path,
            )
        except Exception as exc:
            logger.warning("PDF generation failed: %s", exc)
            pdf_path = existing.get("filename")

        return ReportData(
            report_id=existing.get("report_id"),
            filename=pdf_path or existing.get("filename"),
            title=enhanced.get("title", f"Diagnostic Report - {diagnosis_text}"),
            technician_summary=diagnosis_text,
            executive_summary=enhanced.get("executive_summary", ""),
            repair_steps=enhanced.get("repair_steps", repair_steps),
            tools_required=enhanced.get("tools_required", []),
            warnings=enhanced.get("warnings", warnings),
            estimated_cost=enhanced.get("estimated_cost"),
            downtime_estimate=enhanced.get("downtime_estimate"),
        )

    def _load_branding(self, consensus_data: Dict[str, Any]) -> CompanyBranding:
        try:
            from app.models.database import Session, Company
            db = Session()
            try:
                company = db.query(Company).first()
                if company:
                    return CompanyBranding(
                        company_name=company.name or "Diagnostic Swarm",
                        primary_color="#1a73e8",
                        secondary_color="#34a853",
                    )
            finally:
                db.close()
        except Exception:
            pass
        return CompanyBranding()

    def _enhance_report(self, diagnosis, severity, confidence, repair_steps, warnings) -> dict:
        prompt = (
            "You are a technical report writer for industrial maintenance. "
            "Enhance the following diagnosis report fields with professional engineering language. "
            "Return ONLY valid JSON:\n\n"
            "{\n"
            '  "title": "<refined report title>",\n'
            '  "executive_summary": "<1-2 sentence executive summary>",\n'
            '  "repair_steps": ["<enhanced step>"],\n'
            '  "tools_required": ["<tool>"],\n'
            '  "warnings": ["<warning>"],\n'
            '  "estimated_cost": "<rough cost bracket or null>",\n'
            '  "downtime_estimate": "<duration estimate>"\n'
            "}\n\n"
            f"Diagnosis: {diagnosis}\n"
            f"Severity: {severity}\n"
            f"Confidence: {confidence:.0%}\n"
            f"Current repair steps: {'; '.join(repair_steps)}\n"
            f"Current warnings: {'; '.join(warnings)}"
        )

        try:
            response = self._call_gemini(prompt, model=self.gemini.flash_model)
            data = json.loads(response)
            return data if isinstance(data, dict) else {}
        except Exception as exc:
            logger.warning("Report reasoning failed: %s", exc)
            return {}

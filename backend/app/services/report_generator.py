import io
import logging
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import matplotlib
import matplotlib.pyplot as plt
import qrcode
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from app.config import get_settings

matplotlib.use("Agg")

logger = logging.getLogger(__name__)


@dataclass
class CompanyBranding:
    company_name: str = "Diagnostic Swarm"
    logo_path: Optional[str] = None
    primary_color: str = "#1a73e8"
    secondary_color: str = "#34a853"
    accent_color: str = "#ea4335"
    text_color: str = "#202124"
    background_color: str = "#f8f9fa"


class PDFReportGenerator:
    def __init__(self, branding: Optional[CompanyBranding] = None):
        self.branding = branding or CompanyBranding()
        self.settings = get_settings()
        self.report_dir = Path(self.settings.REPORT_DIR)
        self.report_dir.mkdir(parents=True, exist_ok=True)

        self.styles = getSampleStyleSheet()
        self._build_styles()

    def _build_styles(self):
        self.styles.add(ParagraphStyle(
            name="ReportTitle",
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=26,
            textColor=colors.HexColor(self.branding.primary_color),
            alignment=TA_CENTER,
            spaceAfter=12,
        ))
        self.styles.add(ParagraphStyle(
            name="ReportSubtitle",
            fontName="Helvetica",
            fontSize=12,
            leading=14,
            textColor=colors.HexColor(self.branding.text_color),
            alignment=TA_CENTER,
            spaceAfter=20,
        ))
        self.styles.add(ParagraphStyle(
            name="SectionHeader",
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=16,
            textColor=colors.HexColor(self.branding.primary_color),
            spaceBefore=14,
            spaceAfter=8,
            borderPadding=4,
        ))
        self.styles.add(ParagraphStyle(
            name="BodyText",
            fontName="Helvetica",
            fontSize=10,
            leading=13,
            textColor=colors.HexColor(self.branding.text_color),
            spaceAfter=8,
        ))
        self.styles.add(ParagraphStyle(
            name="BulletText",
            fontName="Helvetica",
            fontSize=10,
            leading=13,
            textColor=colors.HexColor(self.branding.text_color),
            leftIndent=16,
            bulletIndent=8,
            spaceAfter=4,
            bulletFontName="Helvetica-Bold",
        ))
        self.styles.add(ParagraphStyle(
            name="FooterText",
            fontName="Helvetica",
            fontSize=8,
            leading=10,
            textColor=colors.grey,
            alignment=TA_CENTER,
        ))

    def generate(
        self,
        diagnosis_data: Dict[str, Any],
        machine_data: Optional[Dict[str, Any]] = None,
        maintenance_data: Optional[List[Dict[str, Any]]] = None,
        timeline_data: Optional[List[Dict[str, Any]]] = None,
        references: Optional[List[str]] = None,
        machine_image_path: Optional[str] = None,
        company_logo_path: Optional[str] = None,
    ) -> str:
        filename = f"report_{int(datetime.utcnow().timestamp())}.pdf"
        filepath = self.report_dir / filename

        doc = BaseDocTemplate(
            str(filepath),
            pagesize=A4,
            leftMargin=20 * mm,
            rightMargin=20 * mm,
            topMargin=24 * mm,
            bottomMargin=24 * mm,
        )

        frame = Frame(
            doc.leftMargin,
            doc.bottomMargin,
            doc.width,
            doc.height,
            id="normal",
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
        )

        doc.addPageTemplates([
            PageTemplate(id="main", frames=frame, onPage=self._on_page),
        ])

        story = []
        self._add_cover(story, diagnosis_data, machine_data, company_logo_path)
        story.append(PageBreak())

        self._add_diagnosis_section(story, diagnosis_data)
        self._add_confidence_section(story, diagnosis_data)
        self._add_machine_section(story, machine_data, machine_image_path)
        self._add_repair_section(story, diagnosis_data)
        self._add_maintenance_section(story, diagnosis_data, maintenance_data)
        self._add_safety_section(story, diagnosis_data)
        self._add_timeline_section(story, timeline_data)
        self._add_references_section(story, references)
        self._add_qr_section(story, diagnosis_data, filepath.name)

        doc.build(story)
        logger.info("Generated PDF report: %s", filepath)
        return str(filepath)

    def _on_page(self, canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawRightString(
            A4[0] - doc.rightMargin,
            doc.bottomMargin - 10 * mm,
            f"Page {doc.page} | {self.branding.company_name} | {datetime.utcnow().strftime('%Y-%m-%d')}",
        )
        if self.branding.logo_path and Path(self.branding.logo_path).exists():
            canvas.drawImage(
                self.branding.logo_path,
                doc.leftMargin,
                A4[1] - 18 * mm,
                width=40,
                height=20,
                preserveAspectRatio=True,
                mask="auto",
            )
        canvas.restoreState()

    def _add_cover(self, story, diagnosis_data, machine_data, logo_path):
        story.append(Spacer(1, 40 * mm))
        if logo_path and Path(logo_path).exists():
            story.append(Image(logo_path, width=80, height=40))
            story.append(Spacer(1, 10 * mm))

        story.append(Paragraph("Enterprise Diagnostic Report", self.styles["ReportTitle"]))
        story.append(Paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", self.styles["ReportSubtitle"]))
        story.append(Spacer(1, 20 * mm))

        meta = []
        if machine_data:
            meta.append(["Machine", machine_data.get("name", "N/A")])
            meta.append(["Equipment Type", machine_data.get("equipment_type", "N/A")])
            meta.append(["Location", machine_data.get("location", "N/A")])
        meta.append(["Fault", diagnosis_data.get("diagnosis", "N/A")])
        meta.append(["Severity", diagnosis_data.get("severity", "N/A")])
        meta.append(["Confidence", f"{diagnosis_data.get('confidence', 0.0):.1%}"])

        t = Table(meta, colWidths=[60 * mm, 80 * mm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(self.branding.primary_color)),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 12),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor(self.branding.background_color)),
            ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (1, 1), (1, -1), "Helvetica"),
            ("FONTSIZE", (0, 1), (-1, -1), 10),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(self.branding.background_color)]),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ]))
        story.append(t)

    def _add_diagnosis_section(self, story, data):
        story.append(Paragraph("Diagnosis Summary", self.styles["SectionHeader"]))
        diagnosis = data.get("diagnosis", "N/A")
        story.append(Paragraph(diagnosis, self.styles["BodyText"]))

        swarm = data.get("swarm_state")
        if swarm:
            agents = swarm.get("agents_invoked", [])
            if agents:
                story.append(Paragraph(f"Agents invoked: {', '.join(agents)}", self.styles["BodyText"]))

    def _add_confidence_section(self, story, data):
        story.append(Paragraph("Confidence Assessment", self.styles["SectionHeader"]))
        confidence = float(data.get("confidence", 0.0))
        chart_path = self._generate_confidence_chart(confidence)
        img = Image(chart_path, width=120, height=60)
        story.append(img)
        story.append(Paragraph(f"Overall confidence: {confidence:.1%}", self.styles["BodyText"]))

    def _add_machine_section(self, story, machine_data, image_path):
        story.append(Paragraph("Machine Information", self.styles["SectionHeader"]))
        if machine_data:
            rows = [
                ["Field", "Value"],
                ["Name", machine_data.get("name", "N/A")],
                ["Type", machine_data.get("equipment_type", "N/A")],
                ["Manufacturer", machine_data.get("manufacturer", "N/A")],
                ["Model", machine_data.get("model", "N/A")],
                ["Serial", machine_data.get("serial_number", "N/A")],
                ["Location", machine_data.get("location", "N/A")],
            ]
            t = Table(rows, colWidths=[50 * mm, 100 * mm])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(self.branding.secondary_color)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor(self.branding.background_color)),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(t)

        if image_path and Path(image_path).exists():
            story.append(Spacer(1, 6))
            story.append(Paragraph("Machine Image", self.styles["SectionHeader"]))
            story.append(Image(image_path, width=140, height=100, preserveAspectRatio=True))

    def _add_repair_section(self, story, data):
        story.append(Paragraph("Repair Steps & Tools", self.styles["SectionHeader"]))
        repair_steps = data.get("repair_steps", [])
        if repair_steps:
            for i, step in enumerate(repair_steps, 1):
                story.append(Paragraph(f"{i}. {step}", self.styles["BulletText"]))
        else:
            story.append(Paragraph("No specific repair steps generated.", self.styles["BodyText"]))

        tools = data.get("tools_required", [])
        if tools:
            story.append(Paragraph("Tools Required:", self.styles["BodyText"]))
            for tool in tools:
                story.append(Paragraph(f"• {tool}", self.styles["BulletText"]))

    def _add_maintenance_section(self, story, data, maintenance_records):
        story.append(Paragraph("Maintenance Plan", self.styles["SectionHeader"]))
        report_data = data.get("report") or {}
        story.append(Paragraph(f"Type: {report_data.get('maintenance_type', 'N/A')}", self.styles["BodyText"]))
        story.append(Paragraph(f"Priority: {report_data.get('priority', 'N/A')}", self.styles["BodyText"]))
        story.append(Paragraph(f"Est. Downtime: {report_data.get('downtime_estimate', 'N/A')}", self.styles["BodyText"]))
        story.append(Paragraph(f"Est. Cost: {report_data.get('estimated_cost', 'N/A')}", self.styles["BodyText"]))

        if maintenance_records:
            story.append(Paragraph("Historical Maintenance Records", self.styles["BodyText"]))
            rows = [["Date", "Type", "Status", "Technician"]]
            for rec in maintenance_records[:10]:
                rows.append([
                    rec.get("created_at", "")[:10] if rec.get("created_at") else "",
                    rec.get("maintenance_type", ""),
                    rec.get("status", ""),
                    rec.get("assigned_technician", ""),
                ])
            self._add_dynamic_table(story, rows)

    def _add_safety_section(self, story, data):
        story.append(Paragraph("Safety Assessment", self.styles["SectionHeader"]))
        warnings = data.get("warnings", [])
        if warnings:
            story.append(Paragraph("Warnings:", self.styles["BodyText"]))
            for w in warnings:
                story.append(Paragraph(f"• {w}", self.styles["BulletText"]))
        else:
            story.append(Paragraph("No specific safety warnings generated.", self.styles["BodyText"]))

    def _add_timeline_section(self, story, timeline_data):
        story.append(Paragraph("Event Timeline", self.styles["SectionHeader"]))
        if timeline_data:
            rows = [["Timestamp", "Event", "Details"]]
            for event in timeline_data:
                rows.append([
                    event.get("created_at", "")[:19] if event.get("created_at") else "",
                    event.get("event_type", ""),
                    (event.get("description", "") or "")[:120],
                ])
            self._add_dynamic_table(story, rows)
        else:
            story.append(Paragraph("No timeline events recorded.", self.styles["BodyText"]))

    def _add_references_section(self, story, references):
        story.append(Paragraph("References", self.styles["SectionHeader"]))
        if references:
            for i, ref in enumerate(references[:10], 1):
                story.append(Paragraph(f"{i}. {ref[:200]}", self.styles["BulletText"]))
        else:
            story.append(Paragraph("No external references available.", self.styles["BodyText"]))

    def _add_qr_section(self, story, data, filename):
        story.append(Paragraph("Digital Access", self.styles["SectionHeader"]))
        qr_path = self._generate_qr_code(data, filename)
        story.append(Image(qr_path, width=60, height=60))
        story.append(Paragraph("Scan for digital report access", self.styles["BodyText"]))

    def _add_dynamic_table(self, story, rows):
        if not rows or len(rows) < 2:
            return
        available_width = 160 * mm
        col_widths = [available_width / len(rows[0])] * len(rows[0])
        t = Table(rows, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(self.branding.primary_color)),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 9),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor(self.branding.background_color)),
            ("FONTSIZE", (0, 1), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(t)
        story.append(Spacer(1, 4))

    def _generate_confidence_chart(self, confidence: float) -> str:
        fig, ax = plt.subplots(figsize=(4, 2), dpi=100)
        categories = ["Confidence"]
        values = [confidence * 100]
        bars = ax.barh(categories, values, color=self.branding.primary_color, height=0.4)
        ax.set_xlim(0, 100)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=8)
        ax.set_yticks([])
        for bar, val in zip(bars, values):
            ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2, f"{val:.0f}%", va="center", fontsize=9)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_visible(False)
        ax.set_title("Confidence Score", fontsize=10, pad=10)
        plt.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight", transparent=True)
        plt.close(fig)
        buf.seek(0)
        path = self.report_dir / f"chart_{int(datetime.utcnow().timestamp())}.png"
        with open(path, "wb") as f:
            f.write(buf.read())
        return str(path)

    def _generate_qr_code(self, data: Dict[str, Any], filename: str) -> str:
        qr_data = f"diagnostic-report:{filename}:{data.get('diagnosis', '')}"
        qr = qrcode.QRCode(version=4, box_size=4, border=2)
        qr.add_data(qr_data)
        qr.make(fit=True)
        img = qr.make_image(fill_color=self.branding.primary_color, back_color="white")
        path = self.report_dir / f"qr_{int(datetime.utcnow().timestamp())}.png"
        img.save(path)
        return str(path)

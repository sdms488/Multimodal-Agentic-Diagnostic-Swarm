import json
import logging
from typing import Any, Dict

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.models.schemas import (
    SwarmDiagnosisRequest,
    SwarmDiagnosisResponse,
    ReportData,
)
from app.core.graph import DiagnosticGraph, DiagnosticState

logger = logging.getLogger(__name__)

router = APIRouter()

STAGE_LABELS = {
    "supervisor": "Initializing",
    "vision": "Vision Running",
    "ocr": "OCR Running",
    "video": "Video Running",
    "retrieval": "Retrieval Running",
    "memory": "Memory Running",
    "mechanical": "Reasoning",
    "electrical": "Reasoning",
    "safety": "Reasoning",
    "maintenance": "Reasoning",
    "consensus": "Generating Report",
    "report": "Completed",
}


@router.websocket("/ws/diagnose")
async def websocket_diagnose(websocket: WebSocket):
    await websocket.accept()
    try:
        raw = await websocket.receive_text()
        payload = json.loads(raw)
        request = SwarmDiagnosisRequest(**payload)
    except Exception as exc:
        await websocket.send_json({"type": "error", "message": f"Invalid request: {exc}"})
        await websocket.close()
        return

    graph = DiagnosticGraph()

    try:
        if request.image_paths or request.video_paths:
            await websocket.send_json({"type": "stage", "stage": "Uploading"})

        initial = DiagnosticState(
            query=request.query,
            machine_id=request.machine_id,
            image_paths=request.image_paths or [],
            video_paths=request.video_paths or [],
            top_k=request.top_k,
        )

        await websocket.send_json({"type": "stage", "stage": "Initializing"})

        async for event in graph.graph.astream(initial):
            if isinstance(event, dict):
                for node_name in event:
                    stage = STAGE_LABELS.get(node_name)
                    if stage:
                        await websocket.send_json({"type": "stage", "stage": stage})

        final_state = await graph.graph.ainvoke(initial)

        consensus = final_state.get("consensus_data", {})
        if hasattr(consensus, "model_dump"):
            consensus = consensus.model_dump()
        response = SwarmDiagnosisResponse(**consensus)
        report = final_state.get("report_data", {})
        if hasattr(report, "model_dump"):
            report = report.model_dump()
        if report:
            response.report = ReportData(**report)

        await websocket.send_json({"type": "result", "data": response.model_dump()})
        await websocket.send_json({"type": "completed"})
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as exc:
        logger.exception("WebSocket diagnose failed")
        try:
            await websocket.send_json({"type": "error", "message": str(exc)})
        except Exception:
            pass
    finally:
        try:
            await websocket.close()
        except Exception:
            pass

from fastapi import APIRouter, HTTPException
from app.models.schemas import SwarmDiagnosisRequest, SwarmDiagnosisResponse
from app.core.supervisor import SupervisorAgent

supervisor = SupervisorAgent()
router = APIRouter()


@router.post("/diagnose", response_model=SwarmDiagnosisResponse)
def diagnose(request: SwarmDiagnosisRequest):
    try:
        return supervisor.diagnose(
            query=request.query,
            machine_id=request.machine_id,
            image_paths=request.image_paths,
            video_paths=request.video_paths,
        )
    except HTTPException:
        raise
    except Exception as e:
        msg = str(e)
        if "does not support image input" in msg or "image" in msg.lower():
            raise HTTPException(
                status_code=400,
                detail="The current AI model does not support image input. Please remove the image and use text-only diagnosis, or switch to a vision-capable model.",
            )
        raise HTTPException(status_code=500, detail=f"Diagnosis failed: {msg}")


def get_supervisor():
    return supervisor

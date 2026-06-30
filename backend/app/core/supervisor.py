import logging
from typing import Optional, Dict, Any

from app.core.graph import DiagnosticGraph
from app.services.gemini import GeminiService

logger = logging.getLogger(__name__)


class SupervisorAgent:
    def __init__(self):
        self.gemini = GeminiService()
        self.graph = DiagnosticGraph()

    def diagnose(
        self,
        query: str,
        machine_id: Optional[str] = None,
        image_paths: Optional[list[str]] = None,
        video_paths: Optional[list[str]] = None,
    ) -> Any:
        return self.graph.run(
            query=query,
            machine_id=machine_id,
            image_paths=image_paths,
            video_paths=video_paths,
        )

    def process(self, query: str) -> Dict[str, Any]:
        result = self.diagnose(query)
        return result.model_dump()

    def stream(self, query: str, **kwargs):
        yield from self.graph.stream(query, **kwargs)

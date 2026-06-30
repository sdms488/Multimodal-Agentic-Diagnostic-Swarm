import logging
from typing import Any, Dict, Optional

from app.agents.base import BaseAgent
from app.schemas import RetrievalResult
from app.services.vectorstore import VectorStore


class RetrievalAgent(BaseAgent):
    def __init__(
        self,
        gemini=None,
        vectorstore: Optional[VectorStore] = None,
    ):
        super().__init__(gemini=gemini)
        self.vectorstore = vectorstore or VectorStore(gemini=self.gemini)

    def analyze(self, state: Any) -> RetrievalResult:
        query = getattr(state, "query", "") or ""
        machine_id = getattr(state, "machine_id", None)
        top_k = getattr(state, "top_k", None)

        filters: Dict[str, Any] = {}
        if machine_id:
            filters["document_id"] = machine_id

        documents, scores, sources = self.vectorstore.search(
            query,
            top_k=top_k,
            filters=filters if filters else None,
        )

        confidence = self.vectorstore._compute_confidence(scores)

        return RetrievalResult(
            documents=documents,
            sources=sources,
            confidence=confidence,
            chunk_ids=[],
        )

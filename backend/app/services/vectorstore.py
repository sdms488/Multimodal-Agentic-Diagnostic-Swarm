import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import faiss
import numpy as np

from app.config import get_settings
from app.services.gemini import GeminiService

logger = logging.getLogger(__name__)


class VectorStore:
    def __init__(self, gemini: Optional[GeminiService] = None):
        settings = get_settings()
        self.gemini = gemini or GeminiService()
        self.index_path = Path(settings.VECTORSTORE_PATH)
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self.dimension = settings.VECTORSTORE_DIM
        self.top_k = settings.TOP_K_RETRIEVAL
        self.index_type = getattr(settings, "FAISS_INDEX_TYPE", "hnsw").lower()
        self.metric_type_str = getattr(settings, "FAISS_METRIC", "ip").lower()

        self.index = self._load_or_create_index()
        self.metadata: dict = self._load_metadata()

    def _resolve_metric(self) -> int:
        if self.metric_type_str == "l2":
            return faiss.METRIC_L2
        return faiss.METRIC_INNER_PRODUCT

    def _load_or_create_index(self) -> faiss.Index:
        if self.index_path.exists():
            try:
                loaded = faiss.read_index(str(self.index_path))
                return loaded
            except Exception as e:
                logger.warning("Failed to load FAISS index: %s", e)

        metric = self._resolve_metric()
        if self.index_type == "hnsw":
            m = getattr(get_settings(), "FAISS_HNSW_M", 32)
            index = faiss.IndexHNSWFlat(self.dimension, m)
            index.metric_type = metric
            index.hnsw.efConstruction = getattr(get_settings(), "FAISS_HNSW_EF_CONSTRUCTION", 100)
            index.hnsw.efSearch = getattr(get_settings(), "FAISS_HNSW_EF_SEARCH", 50)
            return index

        if metric == faiss.METRIC_INNER_PRODUCT:
            return faiss.IndexFlatIP(self.dimension)
        return faiss.IndexFlatL2(self.dimension)

    def _load_metadata(self) -> dict:
        metadata_path = self.index_path.with_suffix(".metadata.json")
        if metadata_path.exists():
            try:
                with open(metadata_path, "r") as f:
                    return json.load(f)
            except Exception as e:
                logger.warning("Failed to load metadata: %s", e)
        return {"chunks": {}, "documents": []}

    def add_documents(
        self,
        texts: List[str],
        document_id: str,
        chunk_ids: Optional[List[str]] = None,
    ) -> int:
        if not texts:
            return 0

        embeddings = self.gemini.generate_embeddings(texts)
        if not embeddings:
            return 0

        vectors = np.array(embeddings).astype("float32")
        faiss.normalize_L2(vectors)
        self.index.add(vectors)

        start_idx = len(self.metadata.get("documents", []))
        for i, text in enumerate(texts):
            idx = start_idx + i
            chunk_id = chunk_ids[i] if chunk_ids and i < len(chunk_ids) else f"{document_id}_{i}"
            self.metadata["chunks"][str(idx)] = {
                "text": text,
                "document_id": document_id,
                "chunk_id": chunk_id,
            }

        self.metadata["documents"] = list(set(
            self.metadata.get("documents", []) + [document_id]
        ))
        self._save()
        return len(texts)

    def search(
        self,
        query: str,
        top_k: Optional[int] = None,
        filters: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[str], List[float], List[str]]:
        if top_k is None:
            top_k = self.top_k

        query_embedding = self.gemini.generate_embedding(query)
        query_vector = np.array([query_embedding]).astype("float32")
        faiss.normalize_L2(query_vector)

        candidate_indices = self._get_filtered_indices(filters)
        chunks = self.metadata.get("chunks", {})
        total_chunks = len(chunks)

        if candidate_indices is not None and not candidate_indices:
            return [], [], []

        effective_k = top_k
        candidate_count = len(candidate_indices) if candidate_indices is not None else total_chunks
        if candidate_count == 0:
            return [], [], []
        if candidate_count < effective_k:
            effective_k = candidate_count

        search_k = min(candidate_count, max(effective_k * 5, total_chunks if candidate_indices is None else candidate_count))
        search_k = min(search_k, total_chunks)

        if search_k <= 0:
            return [], [], []

        scores, indices = self.index.search(query_vector, search_k)

        results: List[str] = []
        scores_list: List[float] = []
        sources: List[str] = []
        seen_chunk_ids = set()

        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue

            if candidate_indices is not None and idx not in candidate_indices:
                continue

            chunk_data = chunks.get(str(idx), {})
            if not chunk_data:
                continue

            chunk_id = chunk_data.get("chunk_id", str(idx))
            if chunk_id in seen_chunk_ids:
                continue
            seen_chunk_ids.add(chunk_id)

            results.append(chunk_data.get("text", ""))
            scores_list.append(float(score))
            sources.append(chunk_data.get("document_id", ""))

            if len(results) >= effective_k:
                break

        return results, scores_list, sources

    def _get_filtered_indices(self, filters: Optional[Dict[str, Any]]) -> Optional[List[int]]:
        if not filters:
            return None

        document_id = filters.get("document_id")
        if not document_id:
            return None

        indices = []
        for idx_str, chunk_data in self.metadata.get("chunks", {}).items():
            if chunk_data.get("document_id") == document_id:
                indices.append(int(idx_str))
        return indices

    def _compute_confidence(self, scores: List[float]) -> float:
        if not scores:
            return 0.0
        avg = sum(scores) / len(scores)
        return float(min(1.0, max(0.0, avg)))

    def _save(self):
        faiss.write_index(self.index, str(self.index_path))
        metadata_path = self.index_path.with_suffix(".metadata.json")
        with open(metadata_path, "w") as f:
            json.dump(self.metadata, f)

    def clear(self):
        metric = self._resolve_metric()
        if self.index_type == "hnsw":
            m = getattr(get_settings(), "FAISS_HNSW_M", 32)
            self.index = faiss.IndexHNSWFlat(self.dimension, m)
            self.index.metric_type = metric
            self.index.hnsw.efConstruction = getattr(get_settings(), "FAISS_HNSW_EF_CONSTRUCTION", 100)
            self.index.hnsw.efSearch = getattr(get_settings(), "FAISS_HNSW_EF_SEARCH", 50)
        elif metric == faiss.METRIC_INNER_PRODUCT:
            self.index = faiss.IndexFlatIP(self.dimension)
        else:
            self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = {"chunks": {}, "documents": []}
        self._save()

    def get_document_count(self) -> int:
        return len(self.metadata.get("documents", []))
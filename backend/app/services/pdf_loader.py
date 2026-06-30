import logging
import re
from pathlib import Path
from typing import List, Tuple, Optional

import fitz  # PyMuPDF

from app.config import get_settings

logger = logging.getLogger(__name__)

_HEADER_FOOTER_RE = re.compile(r"^\s*(\d+|\s*[-–—]+\s*|\s*page\s+\d+|\s*chapter\s+\d+|\s*section\s+\d+)\s*$", re.IGNORECASE)
_SEPARATOR_RE = re.compile(r"^\s*[-–—_=+\*]{2,}\s*$")
_SENTENCE_BOUNDARY_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")


class PDFLoader:
    def __init__(self):
        self.chunk_size = get_settings().CHUNK_SIZE
        self.chunk_overlap = get_settings().CHUNK_OVERLAP

    def load(self, pdf_path: str) -> List[Tuple[str, int]]:
        path = Path(pdf_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

        chunks = []
        doc = fitz.open(str(path))

        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            page_chunks = self._chunk_text(text, page_num + 1)
            chunks.extend(page_chunks)

        doc.close()
        return chunks

    def _clean_text(self, text: str) -> str:
        lines = text.split("\n")
        cleaned = []
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            if _HEADER_FOOTER_RE.match(stripped):
                continue
            if _SEPARATOR_RE.match(stripped):
                continue
            cleaned.append(stripped)
        return " ".join(cleaned)

    def _split_sentences(self, text: str) -> List[str]:
        sentences = _SENTENCE_BOUNDARY_RE.split(text)
        return [s.strip() for s in sentences if s.strip()]

    def _chunk_text(self, text: str, page_num: int) -> List[Tuple[str, int]]:
        clean = self._clean_text(text)
        if not clean:
            return []

        sentences = self._split_sentences(clean)
        chunks: List[Tuple[str, int]] = []
        current: List[str] = []
        current_words = 0

        for sentence in sentences:
            words = sentence.split()
            word_count = len(words)
            if not word_count:
                continue

            if current_words + word_count > self.chunk_size and current:
                chunk_text = " ".join(current)
                chunks.append((chunk_text, page_num))
                overlap: List[str] = []
                overlap_words = 0
                for s in reversed(current):
                    sw = len(s.split())
                    if overlap_words + sw > self.chunk_overlap:
                        break
                    overlap.insert(0, s)
                    overlap_words += sw
                current = overlap
                current_words = overlap_words

            current.append(sentence)
            current_words += word_count

        if current:
            chunks.append((" ".join(current), page_num))

        return chunks


class ManualIndexer:
    def __init__(self, vectorstore: Optional["VectorStore"] = None):
        self.loader = PDFLoader()
        self.vectorstore = vectorstore

    def index_manual(
        self,
        pdf_path: str,
        document_id: str,
    ) -> int:
        chunks_with_pages = self.loader.load(pdf_path)
        texts = [chunk for chunk, _ in chunks_with_pages]

        if self.vectorstore:
            return self.vectorstore.add_documents(
                texts,
                document_id,
                chunk_ids=[f"{document_id}_{i}" for i in range(len(texts))],
            )
        return 0

    def index_directory(
        self,
        directory: str,
        document_id_prefix: Optional[str] = None,
    ) -> int:
        dir_path = Path(directory)
        total_chunks = 0

        for pdf_file in dir_path.rglob("*.pdf"):
            doc_id = document_id_prefix or pdf_file.stem
            try:
                chunks = self.index_manual(str(pdf_file), doc_id)
                total_chunks += chunks
                logger.info("Indexed %s (%d chunks)", pdf_file.name, chunks)
            except Exception as e:
                logger.error("Failed to index %s: %s", pdf_file, e)

        return total_chunks
"""Load PDF, TXT and DOCX files and split them into traceable text chunks."""
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import fitz
from docx import Document


class DocumentLoader:
    """Extract document text and retain source/page metadata for citations."""

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        if chunk_size <= 0 or chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError("chunk_size must be positive and chunk_overlap smaller than chunk_size.")
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def _split_text(
        self,
        text: str,
        metadata: Dict[str, Any],
        page_num: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        text = (text or "").strip()
        if not text:
            return []
        step = self.chunk_size - self.chunk_overlap
        chunks = []
        for start in range(0, len(text), step):
            piece = text[start:start + self.chunk_size].strip()
            if len(piece) < 40:
                continue
            item_metadata = dict(metadata)
            if page_num is not None:
                item_metadata["page"] = page_num
            chunks.append({"text": piece, "metadata": item_metadata})
        return chunks

    def load_pdf(self, file_path: str) -> List[Dict[str, Any]]:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF file not found: {file_path}")
        chunks: List[Dict[str, Any]] = []
        with fitz.open(file_path) as pdf:
            base = {
                "source": Path(file_path).name,
                "title": Path(file_path).name,
                "pages": len(pdf),
                "file_type": "pdf",
            }
            for page_index, page in enumerate(pdf, start=1):
                page_metadata = dict(base)
                chunks.extend(self._split_text(page.get_text("text"), page_metadata, page_index))
        return chunks

    def load_text(self, file_path: str) -> List[Dict[str, Any]]:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Text file not found: {file_path}")
        text = Path(file_path).read_text(encoding="utf-8", errors="replace")
        metadata = {
            "source": Path(file_path).name,
            "title": Path(file_path).name,
            "file_type": "text",
        }
        return self._split_text(text, metadata)

    def load_docx(self, file_path: str) -> List[Dict[str, Any]]:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"DOCX file not found: {file_path}")
        doc = Document(file_path)
        text = "\n".join(p.text for p in doc.paragraphs if p.text and p.text.strip())
        metadata = {
            "source": Path(file_path).name,
            "title": Path(file_path).name,
            "file_type": "docx",
        }
        return self._split_text(text, metadata)

    def _create_chunks(
        self,
        text: str,
        metadata: Dict[str, Any],
        page_num: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Backward-compatible alias for the original chunking helper."""
        return self._split_text(text, metadata, page_num)

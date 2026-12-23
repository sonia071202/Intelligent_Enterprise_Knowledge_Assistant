"""Persistent local FAISS vector store for uploaded knowledge documents."""
import json
from pathlib import Path
from typing import Any, Dict, List

import faiss
import numpy as np

from insight_scope.config.config import VECTOR_DB_PATH


class VectorStore:
    """Store normalized embeddings and retrieve the most relevant chunks."""

    def __init__(self, index_dir: str = VECTOR_DB_PATH):
        self.index_dir = Path(index_dir)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.index_path = str(self.index_dir / "ieka.index")
        self.metadata_path = self.index_dir / "documents.json"
        self.vector_db_type = "faiss"
        self.db_type = "faiss"
        self.index = None
        self.metadata: Dict[str, Any] = {"documents": []}
        self._load()

    def _load(self) -> None:
        if self.metadata_path.exists():
            try:
                self.metadata = json.loads(self.metadata_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                self.metadata = {"documents": []}
        if Path(self.index_path).exists():
            try:
                self.index = faiss.read_index(self.index_path)
            except Exception:
                self.index = None

    def _save(self) -> None:
        if self.index is not None:
            faiss.write_index(self.index, self.index_path)
        self.metadata_path.write_text(
            json.dumps(self.metadata, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def has_documents(self) -> bool:
        return bool(self.metadata.get("documents")) and self.index is not None

    def add_documents(self, chunks: List[Dict[str, Any]], embeddings) -> None:
        if not chunks:
            return
        vectors = np.asarray(embeddings, dtype="float32")
        if vectors.ndim != 2 or len(vectors) != len(chunks):
            raise ValueError("Each document chunk must have exactly one embedding.")

        if self.index is None:
            self.index = faiss.IndexFlatIP(vectors.shape[1])
        elif self.index.d != vectors.shape[1]:
            raise ValueError("Embedding dimensions do not match the existing FAISS index.")

        self.index.add(vectors)
        self.metadata.setdefault("documents", []).extend(chunks)
        self._save()

    def similarity_search(self, query_embedding, k: int = 4) -> List[Dict[str, Any]]:
        if not self.has_documents():
            return []
        vector = np.asarray(query_embedding, dtype="float32").reshape(1, -1)
        scores, indices = self.index.search(vector, min(k, self.index.ntotal))
        documents = self.metadata.get("documents", [])
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(documents):
                continue
            item = documents[int(idx)]
            results.append({
                "text": item.get("text", ""),
                "metadata": item.get("metadata", {}),
                "score": float(score),
            })
        return results

    def search(self, query_embedding, k: int = 4) -> List[Dict[str, Any]]:
        return self.similarity_search(query_embedding, k=k)

    def reset(self) -> None:
        self.index = None
        self.metadata = {"documents": []}
        for path in (Path(self.index_path), self.metadata_path):
            if path.exists():
                path.unlink()

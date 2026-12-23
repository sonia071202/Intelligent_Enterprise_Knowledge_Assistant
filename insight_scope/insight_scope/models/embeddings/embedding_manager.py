"""Hugging Face sentence-transformer embeddings used by IEKA."""
from functools import lru_cache
from typing import List

from sentence_transformers import SentenceTransformer

from insight_scope.config.config import EMBEDDING_MODEL


@lru_cache(maxsize=1)
def _load_model(model_name: str) -> SentenceTransformer:
    """Load the embedding model once per running app process."""
    return SentenceTransformer(model_name, device="cpu")


class EmbeddingManager:
    """Create document and query embeddings with the same model."""

    def __init__(self, model_name: str = EMBEDDING_MODEL):
        self.model_name = model_name
        self.model = _load_model(model_name)

    def generate_embeddings(self, texts: List[str]):
        if not texts:
            return []
        vectors = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return vectors.astype("float32")

    def get_query_embedding(self, query: str):
        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")
        vector = self.model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )[0]
        return vector.astype("float32")

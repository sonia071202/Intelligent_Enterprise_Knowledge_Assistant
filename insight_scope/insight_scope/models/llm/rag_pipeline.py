"""Gemini-powered retrieval-augmented generation pipeline."""
import os
from typing import Any, Dict, Optional

from google import genai

from insight_scope.config.config import GEMINI_MODEL
from insight_scope.models.embeddings.embedding_manager import EmbeddingManager
from insight_scope.models.embeddings.vector_store import VectorStore


def _read_secret(name: str) -> Optional[str]:
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st
        return st.secrets.get(name)
    except Exception:
        return None


class RAGPipeline:
    """Retrieve relevant document chunks and ask Gemini to answer from them."""

    def __init__(self, top_k: int = 4):
        self.top_k = top_k
        # Load the embedding model only when a document is uploaded or a query is made.
        # This keeps the initial Streamlit page load responsive.
        self.embedding_manager = None
        self.vector_store = VectorStore()
        self.prompt_template = (
            "You are a helpful document question-answering assistant. "
            "Answer using only the context below. If the answer is not present, "
            "say that the uploaded documents do not contain enough information. "
            "Do not invent facts.\n\nContext:\n{context}\n\nQuestion: {query}\n\nAnswer:"
        )

    def set_prompt_template(self, template: str) -> None:
        self.prompt_template = template

    def query(self, question: str) -> Dict[str, Any]:
        api_key = _read_secret("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "Gemini API key is not configured. Add GEMINI_API_KEY in "
                "Streamlit app Settings → Secrets, or set it as an environment variable."
            )

        if self.embedding_manager is None:
            self.embedding_manager = EmbeddingManager()
        query_vector = self.embedding_manager.get_query_embedding(question)
        # Re-open the index so documents uploaded later in this Streamlit session
        # are visible even though the pipeline object was created before upload.
        self.vector_store = VectorStore()
        sources = self.vector_store.similarity_search(query_vector, k=self.top_k)
        if not sources:
            return {"answer": "I couldn't find any indexed document content to search.", "sources": []}

        context = "\n\n---\n\n".join(
            f"Source: {item.get('metadata', {}).get('title', item.get('metadata', {}).get('source', 'Uploaded document'))}"
            f" | Page: {item.get('metadata', {}).get('page', 'N/A')}\n"
            f"{item.get('text', '')}"
            for item in sources
        )
        prompt = self.prompt_template.format(context=context, query=question)

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=_read_secret("GEMINI_MODEL") or os.getenv("GEMINI_MODEL", GEMINI_MODEL),
            contents=prompt,
        )
        answer = getattr(response, "text", None)
        if not answer:
            raise RuntimeError("Gemini returned an empty response. Please try again.")
        return {"answer": answer.strip(), "sources": sources}

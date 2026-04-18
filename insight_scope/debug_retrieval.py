import os
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent))

from insight_scope.models.embeddings.embedding_manager import EmbeddingManager
from insight_scope.models.embeddings.vector_store import VectorStore
from insight_scope.models.llm.rag_pipeline import RAGPipeline

def test_retrieval(query):
    pipeline = RAGPipeline()
    print(f"Query: {query}")
    
    # Test retrieval
    sources = pipeline._retrieve_sources(query, top_k=5)
    print(f"\nFound {len(sources)} sources.")
    
    for i, src in enumerate(sources):
        print(f"\n--- Source {i+1} (Score: {src.get('score', 'N/A')}) ---")
        print(f"Metadata: {src.get('metadata')}")
        print(f"Text Snippet: {src.get('text')[:200]}...")

    # Test full query
    # print("\nGenerating answer...")
    # result = pipeline.query(query)
    # print(f"\nAnswer: {result['answer']}")

if __name__ == "__main__":
    test_retrieval("What is the main topic of the Yash Agarwal project report?")

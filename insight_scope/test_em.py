from insight_scope.models.embeddings.embedding_manager import EmbeddingManager
em = EmbeddingManager()
em.generate_embeddings(['test string to see if it works'])
print("SUCCESS!")

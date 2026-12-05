
from app.ingestion.embedding import EmbeddingGenerator
from app.retrieval.vector_store import VectorStore


class Retriever:
    def __init__(self):
        self.embedding_generator = EmbeddingGenerator()
        self.vector_store = VectorStore()

    def retrieve(self, query, top_k=3, department=None, access_tier=None):
        query_embedding = self.embedding_generator.generate_query_embedding(query)

        filters = []

        if department:
            filters.append({"department": department})

        if access_tier:
            filters.append({"access_tier": access_tier})

        if len(filters) == 1:
            where = filters[0]
        elif len(filters) > 1:
            where = {"$and": filters}
        else:
            where = None

        results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k,
            where=where
        )

        return results

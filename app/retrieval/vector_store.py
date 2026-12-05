
import chromadb
from pathlib import Path


class VectorStore:
    def __init__(self, persist_directory="data/chroma_db"):
        Path(persist_directory).mkdir(parents=True, exist_ok=True)

        self.client = chromadb.PersistentClient(
            path=persist_directory
        )

        self.collection = self.client.get_or_create_collection(
            name="datheon_documents_cosine",
            metadata={"hnsw:space": "cosine"}
        )

    def add_documents(self, documents, embeddings, ids, metadatas=None):
        self.collection.upsert(
            documents=documents,
            embeddings=embeddings,
            ids=ids,
            metadatas=metadatas
        )

    def search(self, query_embedding, top_k=3, where=None):
        total_documents = self.collection.count()

        if total_documents == 0:
            return {
                "documents": [[]],
                "metadatas": [[]],
                "distances": [[]],
                "ids": [[]]
            }

        search_options = {
            "query_embeddings": [query_embedding],
            "n_results": min(top_k, total_documents)
        }

        if where is not None:
            search_options["where"] = where

        return self.collection.query(**search_options)

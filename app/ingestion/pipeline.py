
from pathlib import Path
from datetime import date
from uuid import uuid4

from app.ingestion.document_loader import load_document
from app.ingestion.chunker import chunk_text
from app.ingestion.embedding import EmbeddingGenerator
from app.retrieval.vector_store import VectorStore


class DocumentIngestionPipeline:

    def __init__(self):
        self.embedding_generator = EmbeddingGenerator()
        self.vector_store = VectorStore()

    def ingest_document(
        self,
        file_path,
        department="General",
        access_tier="Internal",
        document_date=None
    ):
        file_path = Path(file_path)

        text = load_document(file_path)

        if not text.strip():
            raise ValueError("Document contains no extractable text")

        chunks = chunk_text(
            text=text,
            embedding_generator=self.embedding_generator,
            chunk_size=1000,
            overlap=200,
            similarity_threshold=0.55
        )

        if not chunks:
            raise ValueError("No chunks generated from document")

        embeddings = self.embedding_generator.generate_embeddings(chunks)

        document_date = document_date or date.today().isoformat()

        # Generate a unique ID for this ingestion
        ingestion_id = uuid4().hex

        ids = [
            f"{ingestion_id}_{index}"
            for index in range(len(chunks))
        ]

        metadatas = [
            {
                "filename": file_path.name,
                "department": department,
                "access_tier": access_tier,
                "date": document_date,
                "ingestion_id": ingestion_id
            }
            for _ in chunks
        ]

        self.vector_store.add_documents(
            documents=chunks,
            embeddings=embeddings,
            ids=ids,
            metadatas=metadatas
        )

        return {
            "filename": file_path.name,
            "total_chunks": len(chunks),
            "department": department,
            "access_tier": access_tier,
            "date": document_date,
            "ingestion_id": ingestion_id,
            "status": "success"
        }

    def ingest_batch(
        self,
        file_paths,
        department="General",
        access_tier="Internal",
        document_date=None
    ):
        results = []

        for file_path in file_paths:
            try:
                result = self.ingest_document(
                    file_path=file_path,
                    department=department,
                    access_tier=access_tier,
                    document_date=document_date
                )

                results.append(result)

            except Exception as error:
                results.append({
                    "filename": Path(file_path).name,
                    "status": "failed",
                    "error": str(error)
                })

        successful = sum(
            1 for result in results
            if result["status"] == "success"
        )

        failed = len(results) - successful

        return {
            "total_documents": len(results),
            "successful": successful,
            "failed": failed,
            "results": results
        }

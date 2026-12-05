
import json
import time
from pathlib import Path
from datetime import datetime, timezone

from app.ingestion.pipeline import DocumentIngestionPipeline
from app.retrieval.retriever import Retriever


def benchmark_ingestion(file_paths):
    pipeline = DocumentIngestionPipeline()

    start_time = time.perf_counter()

    result = pipeline.ingest_batch(
        file_paths=file_paths,
        department="Engineering",
        access_tier="Internal"
    )

    total_time = time.perf_counter() - start_time

    total_chunks = sum(
        item.get("total_chunks", 0)
        for item in result["results"]
    )

    return {
        "total_documents": result["total_documents"],
        "successful": result["successful"],
        "failed": result["failed"],
        "total_chunks": total_chunks,
        "total_ingestion_time_seconds": round(total_time, 4),
        "average_time_per_document_seconds": round(
            total_time / len(file_paths), 4
        ) if file_paths else 0,
        "details": result["results"]
    }


def benchmark_retrieval(
    query,
    iterations=5,
    department="Engineering",
    access_tier="Internal"
):
    if iterations <= 0:
        raise ValueError("Iterations must be positive")

    retriever = Retriever()
    timings = []

    for _ in range(iterations):
        start_time = time.perf_counter()

        retriever.retrieve(
            query=query,
            top_k=3,
            department=department,
            access_tier=access_tier
        )

        timings.append(time.perf_counter() - start_time)

    return {
        "query": query,
        "iterations": iterations,
        "filters": {
            "department": department,
            "access_tier": access_tier
        },
        "average_retrieval_time_seconds": round(
            sum(timings) / len(timings), 4
        ),
        "minimum_retrieval_time_seconds": round(min(timings), 4),
        "maximum_retrieval_time_seconds": round(max(timings), 4)
    }


def save_benchmark_report(ingestion_results, retrieval_results):
    report = {
        "project": "Datheon FDE Engineering Internship",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "configuration": {
            "embedding_model": "all-MiniLM-L6-v2",
            "vector_database": "ChromaDB",
            "distance_metric": "cosine",
            "chunk_size": 1000,
            "chunk_overlap": 200,
            "semantic_similarity_threshold": 0.55
        },
        "ingestion_benchmark": ingestion_results,
        "retrieval_benchmark": retrieval_results
    }

    report_directory = Path("reports")
    report_directory.mkdir(parents=True, exist_ok=True)

    report_path = report_directory / "benchmark_report.json"

    report_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    return report_path


if __name__ == "__main__":
    sample_files = [
        "data/sample.txt",
        "data/test.csv",
        "data/test.md"
    ]

    missing_files = [
        file_path
        for file_path in sample_files
        if not Path(file_path).is_file()
    ]

    if missing_files:
        raise FileNotFoundError(
            f"Benchmark files not found: {missing_files}"
        )

    print("\n===== INGESTION BENCHMARK =====")
    ingestion_results = benchmark_ingestion(sample_files)
    print(json.dumps(ingestion_results, indent=4))

    print("\n===== RETRIEVAL BENCHMARK =====")
    retrieval_results = benchmark_retrieval(
        query="What is the Datheon project?",
        iterations=5
    )
    print(json.dumps(retrieval_results, indent=4))

    print("\n===== SAVING BENCHMARK REPORT =====")
    report_path = save_benchmark_report(
        ingestion_results,
        retrieval_results
    )
    print(f"Benchmark report saved: {report_path}")

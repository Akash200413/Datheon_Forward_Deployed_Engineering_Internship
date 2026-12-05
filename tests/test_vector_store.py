
import pytest

from app.retrieval.vector_store import VectorStore


@pytest.fixture
def vector_store(tmp_path):
    return VectorStore(
        persist_directory=str(tmp_path / "test_chroma_db")
    )


def test_add_and_count_documents(vector_store):
    vector_store.add_documents(
        documents=["Python is a programming language."],
        embeddings=[[0.1, 0.2, 0.3]],
        ids=["test_1"],
        metadatas=[
            {
                "department": "Engineering",
                "access_tier": "Internal"
            }
        ]
    )

    assert vector_store.collection.count() == 1


def test_search_documents(vector_store):
    vector_store.add_documents(
        documents=["Python is used for software development."],
        embeddings=[[0.1, 0.2, 0.3]],
        ids=["test_2"]
    )

    results = vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        top_k=1
    )

    assert len(results["documents"][0]) == 1
    assert "Python" in results["documents"][0][0]


def test_metadata_filtering(vector_store):
    vector_store.add_documents(
        documents=[
            "Engineering document",
            "Finance document"
        ],
        embeddings=[
            [0.1, 0.2, 0.3],
            [0.3, 0.2, 0.1]
        ],
        ids=["eng_1", "fin_1"],
        metadatas=[
            {"department": "Engineering"},
            {"department": "Finance"}
        ]
    )

    results = vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        top_k=2,
        where={"department": "Engineering"}
    )

    assert len(results["documents"][0]) == 1
    assert results["metadatas"][0][0]["department"] == "Engineering"


def test_empty_collection_returns_empty_results(vector_store):
    results = vector_store.search(
        query_embedding=[0.1, 0.2, 0.3]
    )

    assert results["documents"] == [[]]
    assert results["metadatas"] == [[]]

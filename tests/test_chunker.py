
from app.ingestion.chunker import chunk_text, split_into_sentences


class FakeEmbeddingGenerator:
    def generate_embeddings(self, sentences):
        embeddings = []

        for sentence in sentences:
            if "finance" in sentence.lower():
                embeddings.append([1.0, 0.0, 0.0])
            elif "engineering" in sentence.lower():
                embeddings.append([0.0, 1.0, 0.0])
            else:
                embeddings.append([0.5, 0.5, 0.0])

        return embeddings


def test_split_into_sentences():
    text = "First sentence. Second sentence! Third sentence?"
    sentences = split_into_sentences(text)

    assert len(sentences) == 3


def test_semantic_chunking():
    text = (
        "Finance department manages company budgets. "
        "Finance department prepares financial reports. "
        "Engineering department develops software. "
        "Engineering department maintains applications."
    )

    generator = FakeEmbeddingGenerator()

    chunks = chunk_text(
        text=text,
        embedding_generator=generator,
        chunk_size=1000,
        overlap=0,
        similarity_threshold=0.55
    )

    assert len(chunks) >= 2
    assert all(chunk.strip() for chunk in chunks)


def test_chunk_size_limit():
    text = (
        "Finance department manages company budgets. "
        "Finance department prepares financial reports. "
        "Engineering department develops software."
    )

    generator = FakeEmbeddingGenerator()

    chunks = chunk_text(
        text=text,
        embedding_generator=generator,
        chunk_size=100,
        overlap=0,
        similarity_threshold=0.55
    )

    assert all(len(chunk) <= 100 for chunk in chunks)


def test_empty_text():
    generator = FakeEmbeddingGenerator()

    chunks = chunk_text(
        text="",
        embedding_generator=generator
    )

    assert chunks == []

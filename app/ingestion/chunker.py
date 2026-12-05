
import re
from typing import List

import numpy as np


def split_into_sentences(text: str) -> List[str]:
    paragraphs = [
        paragraph.strip()
        for paragraph in re.split(r"\n\s*\n", text)
        if paragraph.strip()
    ]

    sentences = []

    for paragraph in paragraphs:
        parts = re.split(r"(?<=[.!?])\s+", paragraph)

        for part in parts:
            sentence = part.strip()
            if sentence:
                sentences.append(sentence)

    return sentences


def split_long_sentence(sentence: str, chunk_size: int) -> List[str]:
    pieces = []
    current = ""

    for word in sentence.split():
        # Handle an unusually long word without exceeding chunk_size.
        if len(word) > chunk_size:
            if current:
                pieces.append(current)
                current = ""

            for start in range(0, len(word), chunk_size):
                pieces.append(word[start:start + chunk_size])

            continue

        candidate = f"{current} {word}".strip()

        if len(candidate) <= chunk_size:
            current = candidate
        else:
            if current:
                pieces.append(current)
            current = word

    if current:
        pieces.append(current)

    return pieces


def get_overlap_sentences(
    sentences: List[str],
    overlap: int
) -> List[str]:
    if not sentences or overlap <= 0:
        return []

    full_text_length = len(" ".join(sentences))

    # Never copy the entire previous chunk.
    if full_text_length <= overlap:
        return []

    selected = []
    selected_length = 0

    for sentence in reversed(sentences):
        added_length = len(sentence) + (1 if selected else 0)

        if selected_length + added_length > overlap:
            break

        selected.insert(0, sentence)
        selected_length += added_length

    return selected


def chunk_text(
    text: str,
    embedding_generator,
    chunk_size: int = 1000,
    overlap: int = 200,
    similarity_threshold: float = 0.55
) -> List[str]:

    if not text.strip():
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    if not 0 <= similarity_threshold <= 1:
        raise ValueError(
            "similarity_threshold must be between 0 and 1"
        )

    sentences = split_into_sentences(text)

    if not sentences:
        return []

    embeddings = np.asarray(
        embedding_generator.generate_embeddings(sentences),
        dtype=float
    )

    if len(embeddings) != len(sentences):
        raise ValueError(
            "Embedding count does not match sentence count"
        )

    chunks = []
    current_sentences = []
    current_length = 0

    for index, sentence in enumerate(sentences):

        # Handle sentences larger than the configured chunk size.
        if len(sentence) > chunk_size:
            if current_sentences:
                chunks.append(" ".join(current_sentences))
                current_sentences = []
                current_length = 0

            chunks.extend(
                split_long_sentence(sentence, chunk_size)
            )
            continue

        if current_sentences:
            previous_embedding = embeddings[index - 1]
            current_embedding = embeddings[index]

            denominator = (
                np.linalg.norm(previous_embedding)
                * np.linalg.norm(current_embedding)
            )

            similarity = (
                float(
                    np.dot(
                        previous_embedding,
                        current_embedding
                    ) / denominator
                )
                if denominator > 1e-10
                else 0.0
            )

            semantic_boundary = (
                similarity < similarity_threshold
            )

            size_boundary = (
                current_length + 1 + len(sentence) > chunk_size
            )

            if semantic_boundary or size_boundary:
                chunks.append(" ".join(current_sentences))

                # Apply overlap only at size boundaries.
                # Semantic boundaries should keep topics separate.
                if size_boundary and not semantic_boundary:
                    current_sentences = get_overlap_sentences(
                        current_sentences,
                        overlap
                    )
                else:
                    current_sentences = []

                current_length = len(" ".join(current_sentences))

                # Remove older overlap sentences if needed.
                while (
                    current_sentences
                    and current_length + 1 + len(sentence) > chunk_size
                ):
                    current_sentences.pop(0)
                    current_length = len(" ".join(current_sentences))

        separator_length = 1 if current_sentences else 0
        new_length = (
            current_length + separator_length + len(sentence)
        )

        if new_length <= chunk_size:
            current_sentences.append(sentence)
            current_length = new_length
        else:
            if current_sentences:
                chunks.append(" ".join(current_sentences))

            current_sentences = [sentence]
            current_length = len(sentence)

    if current_sentences:
        chunks.append(" ".join(current_sentences))

    return chunks

"""Document chunking utilities for creating embeddings-friendly chunks."""

import re
from typing import Optional


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
    separator: str = "\n\n",
) -> list[str]:
    """Split text into chunks for embedding processing."""
    if not text:
        return []

    # First try to split by separator (paragraphs)
    paragraphs = text.split(separator)

    chunks = []
    current_chunk = []
    current_size = 0

    for para in paragraphs:
        para_size = len(para)

        # If paragraph is longer than chunk_size, split by sentences
        if para_size > chunk_size:
            # Split paragraph into sentences
            sentences = split_sentences(para)
            for sentence in sentences:
                if current_size + len(sentence) > chunk_size and current_chunk:
                    # Save current chunk
                    chunks.append(separator.join(current_chunk))
                    # Start new chunk with overlap
                    overlap_text = separator.join(current_chunk[-2:])
                    current_chunk = [overlap_text] if overlap_text else []
                    current_size = len(separator.join(current_chunk))

                current_chunk.append(sentence)
                current_size += len(sentence)
        else:
            if current_size + para_size > chunk_size and current_chunk:
                chunks.append(separator.join(current_chunk))
                overlap_text = separator.join(current_chunk[-2:])
                current_chunk = [overlap_text] if overlap_text else []
                current_size = len(separator.join(current_chunk))

            current_chunk.append(para)
            current_size += para_size

    if current_chunk:
        chunks.append(separator.join(current_chunk))

    return chunks


def split_sentences(text: str) -> list[str]:
    """Split text into sentences for finer chunking."""
    # Use regex to split on sentence-ending punctuation
    sentence_endings = re.compile(r"(?<=[.!?])\s+")
    sentences = sentence_endings.split(text)
    return [s.strip() for s in sentences if s.strip()]


def get_chunks(
    text: str,
    document_id: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> list[dict[str, any]]:
    """Get chunks with metadata for database storage."""
    chunks = chunk_text(text, chunk_size, chunk_overlap)

    return [
        {
            "document_id": document_id,
            "chunk_index": idx,
            "text": chunk,
            "char_count": len(chunk),
            "word_count": len(chunk.split()),
        }
        for idx, chunk in enumerate(chunks)
    ]


def get_overlap_chunks(
    text: str,
    document_id: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> list[dict[str, any]]:
    """Get overlapping chunks for better semantic coverage."""
    if not text:
        return []

    # Simple character-based chunking with overlap
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk_text = text[start:end]

        chunks.append(
            {
                "document_id": document_id,
                "chunk_index": len(chunks),
                "text": chunk_text,
                "start_char": start,
                "end_char": end,
                "char_count": len(chunk_text),
            }
        )

        start = end - chunk_overlap

    return chunks
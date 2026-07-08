"""Spark processors package for document processing."""

from spark.processors.cleaner import clean_text, clean_html
from spark.processors.chunker import chunk_text, get_chunks
from spark.processors.ocr import extract_text_from_image

__all__ = [
    "clean_text",
    "clean_html",
    "chunk_text",
    "get_chunks",
    "extract_text_from_image",
]
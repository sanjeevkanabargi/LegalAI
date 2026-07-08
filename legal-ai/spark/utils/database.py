"""PostgreSQL database utilities for Spark jobs."""

import os
from typing import Any

import psycopg2
from pyspark.sql import DataFrame


def get_db_connection() -> psycopg2.extensions.connection:
    """Get PostgreSQL database connection."""
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        database=os.getenv("POSTGRES_DB", "legalai"),
        user=os.getenv("POSTGRES_USER", "legalai"),
        password=os.getenv("POSTGRES_PASSWORD", "legalai"),
    )


def update_document_metadata(document_id: str, metadata: dict[str, Any]) -> None:
    """Update document metadata in PostgreSQL."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            # Update document status and metadata
            cur.execute(
                """
                UPDATE documents
                SET status = %s,
                    processed_at = NOW(),
                    chunk_count = %s,
                    char_count = %s,
                    word_count = %s,
                    metadata = metadata || %s::jsonb
                WHERE id = %s
                """,
                (
                    metadata.get("status", "processed"),
                    metadata.get("chunk_count", 0),
                    metadata.get("char_count", 0),
                    metadata.get("word_count", 0),
                    psycopg2.extras.Json(metadata),
                    document_id,
                ),
            )
        conn.commit()
    finally:
        conn.close()


def write_chunks_to_postgres(
    df: DataFrame, table_name: str = "document_chunks", mode: str = "append"
) -> None:
    """Write chunks DataFrame to PostgreSQL using JDBC."""
    postgres_url = os.getenv(
        "DATABASE_URL", "jdbc:postgresql://postgres:5432/legalai"
    ).replace("postgresql://", "jdbc:postgresql://")

    properties = {
        "user": os.getenv("POSTGRES_USER", "legalai"),
        "password": os.getenv("POSTGRES_PASSWORD", "legalai"),
        "driver": "org.postgresql.Driver",
    }

    df.write.mode(mode).jdbc(url=postgres_url, table=table_name, properties=properties)


def update_processing_status(document_id: str, status: str) -> None:
    """Update document processing status."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE documents SET status = %s WHERE id = %s",
                (status, document_id),
            )
        conn.commit()
    finally:
        conn.close()
#!/usr/bin/env python
"""Main document processing Spark job.

This job reads raw documents from storage, extracts text, cleans it, chunks it,
and writes the processed data to Parquet format while updating PostgreSQL metadata.
"""

import os
import sys
from typing import Any

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql.functions import col, udf
from pyspark.sql.types import StringType, IntegerType, MapType

from spark.jobs.base_job import BaseJob
from spark.processors.cleaner import clean_text, clean_html
from spark.processors.chunker import get_chunks
from spark.utils.config import get_spark_config
from spark.utils.logging import setup_logging


def extract_text_from_content(content: Any, path: str) -> str:
    """Extract text from document content based on file type."""
    try:
        import fitz

        # PDF processing
        if path.endswith(".pdf"):
            doc = fitz.open(path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text

        # Try to decode as string (for HTML/text files)
        if isinstance(content, bytes):
            text = content.decode("utf-8", errors="ignore")
            if path.endswith(".html") or path.endswith(".htm"):
                from spark.processors.cleaner import clean_html

                return clean_html(text)
            return clean_text(text)

        return ""
    except Exception:
        return ""


def main() -> None:
    """Main entry point for the Spark job."""
    import argparse

    parser = argparse.ArgumentParser(description="Process documents with Spark")
    parser.add_argument("--input-path", required=True, help="Input path for documents")
    parser.add_argument("--output-path", required=True, help="Output path for processed data")
    parser.add_argument("--chunk-size", type=int, default=1000, help="Chunk size in characters")
    parser.add_argument("--chunk-overlap", type=int, default=200, help="Chunk overlap in characters")

    args = parser.parse_args()

    # Setup logging
    logger = setup_logging()

    # Create Spark session
    spark = get_spark_config()

    try:
        logger.info(f"Processing documents from {args.input_path}")

        # Read binary files
        df = spark.read.format("binaryFile").load(args.input_path)

        # Extract text from content
        extract_udf = udf(extract_text_from_content, StringType())
        df = df.withColumn("extracted_text", extract_udf(col("content"), col("path")))

        # Clean text
        clean_udf = udf(clean_text, StringType())
        df = df.withColumn("cleaned_text", clean_udf(col("extracted_text")))

        # Calculate char count
        char_count_udf = udf(lambda x: len(x) if x else 0, IntegerType())
        df = df.withColumn("char_count", char_count_udf(col("cleaned_text")))

        # Write to Parquet
        output_df = df.select(
            col("path").alias("document_path"),
            col("cleaned_text").alias("text"),
            col("char_count"),
            col("length").alias("original_size"),
            col("modificationTime").alias("processed_at"),
        )
        output_df.write.mode("overwrite").parquet(args.output_path)

        logger.info(f"Processed {df.count()} documents")
        logger.info(f"Output written to {args.output_path}")

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
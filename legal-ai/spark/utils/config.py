"""Spark configuration utilities."""

import os
from typing import Any

from pyspark.sql import SparkSession


def get_spark_config() -> SparkSession:
    """Create and configure Spark session for LegalAI."""
    spark = (
        SparkSession.builder.appName("LegalAI-DocumentProcessor")
        # MinIO configuration for S3-compatible storage
        .config("spark.hadoop.fs.s3a.endpoint", os.getenv("MINIO_URL", "http://minio:9000"))
        .config("spark.hadoop.fs.s3a.access.key", os.getenv("MINIO_USER", "minioadmin"))
        .config("spark.hadoop.fs.s3a.secret.key", os.getenv("MINIO_PASSWORD", "minioadmin"))
        .config("spark.hadoop.fs.s3a.path.style.access", "true")
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
        # JDBC for PostgreSQL
        .config("spark.jars.packages", "org.postgresql:postgresql:42.7.0")
        .getOrCreate()
    )

    return spark


def get_minio_config() -> dict[str, str]:
    """Get MinIO configuration."""
    return {
        "endpoint": os.getenv("MINIO_URL", "http://minio:9000"),
        "access_key": os.getenv("MINIO_USER", "minioadmin"),
        "secret_key": os.getenv("MINIO_PASSWORD", "minioadmin"),
    }


def get_postgres_config() -> dict[str, str]:
    """Get PostgreSQL configuration."""
    return {
        "url": os.getenv("DATABASE_URL", "postgresql://legalai:legalai@postgres:5432/legalai"),
        "table": "documents",
    }
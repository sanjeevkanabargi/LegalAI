"""Spark ETL job definitions."""

from spark.jobs.base_job import BaseJob
from spark.jobs.document_processor import process_documents

__all__ = ["BaseJob", "process_documents"]
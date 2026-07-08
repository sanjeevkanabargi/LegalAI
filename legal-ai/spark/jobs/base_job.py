"""Base job class for Spark ETL jobs."""

from abc import ABC, abstractmethod
from typing import Any

from pyspark.sql import DataFrame, SparkSession

from spark.utils.logging import setup_logging


class BaseJob(ABC):
    """Base class for all Spark ETL jobs."""

    def __init__(self, spark: SparkSession = None):
        """Initialize the job."""
        self.spark = spark or self._create_spark_session()
        self.logger = setup_logging()

    def _create_spark_session(self) -> SparkSession:
        """Create Spark session if not provided."""
        from spark.utils.config import get_spark_config

        return get_spark_config()

    @abstractmethod
    def transform(self, df: DataFrame) -> DataFrame:
        """Transform the input DataFrame.

        Args:
            df: Input DataFrame

        Returns:
            Transformed DataFrame
        """
        pass

    def run(self, input_path: str, output_path: str) -> None:
        """Run the job.

        Args:
            input_path: Path to input data
            output_path: Path to write output
        """
        self.logger.info(f"Reading from {input_path}")
        df = self.read(input_path)

        self.logger.info("Transforming data")
        transformed_df = self.transform(df)

        self.logger.info(f"Writing to {output_path}")
        self.write(transformed_df, output_path)

        self.logger.info("Job completed successfully")

    def read(self, path: str) -> DataFrame:
        """Read data from path.

        Args:
            path: Path to read data from

        Returns:
            DataFrame with input data
        """
        if path.endswith(".parquet"):
            return self.spark.read.parquet(path)
        elif path.endswith(".json"):
            return self.spark.read.json(path)
        else:
            return self.spark.read.format("binaryFile").load(path)

    def write(self, df: DataFrame, path: str) -> None:
        """Write data to path.

        Args:
            df: DataFrame to write
            path: Output path
        """
        if path.endswith(".parquet"):
            df.write.mode("overwrite").parquet(path)
        elif path.endswith(".json"):
            df.write.mode("overwrite").json(path)
        else:
            df.write.mode("overwrite").parquet(path)
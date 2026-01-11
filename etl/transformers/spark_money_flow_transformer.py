"""
Spark-based money flow transformer for large-scale processing
Transforms raw money flow events using PySpark DataFrames
"""

from datetime import datetime
from typing import List
from loguru import logger
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window


class SparkMoneyFlowTransformer:
    """Transforms money flow events using PySpark for large-scale processing"""
    
    def __init__(self, spark: SparkSession):
        self.spark = spark
        self.ingestion_timestamp = datetime.now()
    
    def transform(self, raw_data: DataFrame) -> DataFrame:
        """
        Transform raw money flow events using Spark
        
        Args:
            raw_data: Raw Spark DataFrame from extractor
            
        Returns:
            Transformed Spark DataFrame ready for Iceberg
        """
        if raw_data.rdd.isEmpty():
            logger.warning("Empty DataFrame provided for transformation")
            return self.spark.createDataFrame([], raw_data.schema)
        
        record_count = raw_data.count()
        logger.info(f"Transforming {record_count} records using Spark")
        
        # Add ingestion timestamp
        df = raw_data.withColumn(
            "ingestion_timestamp",
            F.lit(self.ingestion_timestamp)
        )
        
        # Add source system
        df = df.withColumn("source_system", F.lit("supabase"))
        
        # Deduplicate based on transaction_id and settlement_date
        # Keep the latest record based on created_at
        window_spec = Window.partitionBy("transaction_id", "settlement_date") \
            .orderBy(F.col("created_at").desc())
        
        df = df.withColumn("row_num", F.row_number().over(window_spec)) \
            .filter(F.col("row_num") == 1) \
            .drop("row_num")
        
        # Convert timestamp strings to proper timestamp types if needed
        timestamp_cols = ["event_timestamp", "created_at", "updated_at"]
        for col in timestamp_cols:
            if col in df.columns:
                df = df.withColumn(
                    col,
                    F.to_timestamp(F.col(col))
                )
        
        # Convert date strings to proper date types if needed
        date_cols = ["settlement_date"]
        for col in date_cols:
            if col in df.columns:
                df = df.withColumn(
                    col,
                    F.to_date(F.col(col))
                )
        
        # Ensure numeric types are correct
        df = df.withColumn(
            "amount",
            F.col("amount").cast("decimal(18,2)")
        )
        
        # Add data quality flags
        df = df.withColumn(
            "is_valid",
            (F.col("amount") > 0) & 
            F.col("from_sector_id").isNotNull() & 
            F.col("to_sector_id").isNotNull()
        )
        
        # Log transformation stats
        final_count = df.count()
        invalid_count = df.filter(~F.col("is_valid")).count()
        
        logger.info(f"Transformation complete: {final_count} records")
        if invalid_count > 0:
            logger.warning(f"Found {invalid_count} invalid records")
        
        return df
    
    def transform_with_enrichment(
        self, 
        raw_data: DataFrame,
        dim_sector: DataFrame
    ) -> DataFrame:
        """
        Transform with sector dimension enrichment
        
        Args:
            raw_data: Raw money flow data
            dim_sector: Sector dimension table
            
        Returns:
            Enriched DataFrame
        """
        df = self.transform(raw_data)
        
        # Enrich with from_sector information
        df = df.join(
            dim_sector.select(
                F.col("sector_id").alias("from_sector_id"),
                F.col("sector_name").alias("from_sector_name"),
                F.col("sector_type").alias("from_sector_type")
            ),
            on="from_sector_id",
            how="left"
        )
        
        # Enrich with to_sector information
        df = df.join(
            dim_sector.select(
                F.col("sector_id").alias("to_sector_id"),
                F.col("sector_name").alias("to_sector_name"),
                F.col("sector_type").alias("to_sector_type")
            ),
            on="to_sector_id",
            how="left"
        )
        
        logger.info("Enrichment with sector dimensions complete")
        return df

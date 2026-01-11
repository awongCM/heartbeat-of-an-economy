"""
Spark session factory for large-scale processing
Configures Spark with Iceberg and S3 support
"""

import os
from typing import Optional
from loguru import logger
from pyspark.sql import SparkSession


class SparkSessionFactory:
    """Factory for creating configured Spark sessions"""
    
    _instance: Optional[SparkSession] = None
    
    @classmethod
    def get_or_create(cls, app_name: str = "heartbeat_etl") -> SparkSession:
        """
        Get or create a Spark session with Iceberg and S3 configuration
        
        Args:
            app_name: Application name for Spark session
            
        Returns:
            Configured SparkSession
        """
        if cls._instance is not None:
            logger.info("Reusing existing Spark session")
            return cls._instance
        
        logger.info(f"Creating new Spark session: {app_name}")
        
        # Get configuration from environment
        catalog_uri = os.getenv("ICEBERG_CATALOG_URI", "http://localhost:8181")
        warehouse = os.getenv("ICEBERG_WAREHOUSE", "s3://warehouse/heartbeat")
        s3_endpoint = os.getenv("MINIO_ENDPOINT", "http://localhost:9000")
        s3_access_key = os.getenv("AWS_ACCESS_KEY_ID", "minioadmin")
        s3_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY", "minioadmin")
        s3_region = os.getenv("AWS_REGION", "us-east-1")
        
        # Build Spark session with Iceberg and S3 configuration
        builder = SparkSession.builder \
            .appName(app_name) \
            .config("spark.jars.packages", "org.postgresql:postgresql:42.7.3,org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.5.0") \
            .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions") \
            .config("spark.sql.catalog.iceberg", "org.apache.iceberg.spark.SparkCatalog") \
            .config("spark.sql.catalog.iceberg.type", "rest") \
            .config("spark.sql.catalog.iceberg.uri", catalog_uri) \
            .config("spark.sql.catalog.iceberg.warehouse", warehouse) \
            .config("spark.sql.catalog.iceberg.s3.endpoint", s3_endpoint) \
            .config("spark.sql.catalog.iceberg.s3.access-key-id", s3_access_key) \
            .config("spark.sql.catalog.iceberg.s3.secret-access-key", s3_secret_key) \
            .config("spark.sql.catalog.iceberg.s3.path-style-access", "true") \
            .config("spark.hadoop.fs.s3a.endpoint", s3_endpoint) \
            .config("spark.hadoop.fs.s3a.access.key", s3_access_key) \
            .config("spark.hadoop.fs.s3a.secret.key", s3_secret_key) \
            .config("spark.hadoop.fs.s3a.path.style.access", "true") \
            .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
            .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false") \
            .config("spark.sql.adaptive.enabled", "true") \
            .config("spark.sql.adaptive.coalescePartitions.enabled", "true")
        
        # Add executor configuration for large-scale processing
        executor_memory = os.getenv("SPARK_EXECUTOR_MEMORY", "4g")
        driver_memory = os.getenv("SPARK_DRIVER_MEMORY", "2g")
        executor_cores = os.getenv("SPARK_EXECUTOR_CORES", "2")
        
        builder = builder \
            .config("spark.executor.memory", executor_memory) \
            .config("spark.driver.memory", driver_memory) \
            .config("spark.executor.cores", executor_cores)
        
        cls._instance = builder.getOrCreate()
        logger.info("Spark session created successfully")
        return cls._instance
    
    @classmethod
    def stop(cls):
        """Stop the current Spark session"""
        if cls._instance is not None:
            logger.info("Stopping Spark session")
            cls._instance.stop()
            cls._instance = None

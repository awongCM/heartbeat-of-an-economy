"""
Spark-based data extractor for large-scale processing
Extracts data from Supabase/Postgres using Spark JDBC
"""

import os
from typing import Optional
from loguru import logger
from pyspark.sql import DataFrame, SparkSession


class SparkSupabaseExtractor:
    """Extracts data from Supabase using Spark JDBC for large-scale processing"""
    
    def __init__(self, spark: SparkSession):
        self.spark = spark
        
        # Get database connection details from environment
        self.jdbc_url = self._build_jdbc_url()
        self.db_properties = {
            "user": os.getenv("SUPABASE_DB_USER", "postgres"),
            "password": os.getenv("SUPABASE_DB_PASSWORD", ""),
            "driver": "org.postgresql.Driver",
            "fetchsize": "10000"
        }
    
    def _build_jdbc_url(self) -> str:
        """Build JDBC connection URL"""
        host = os.getenv("SUPABASE_DB_HOST", "localhost")
        port = os.getenv("SUPABASE_DB_PORT", "5432")
        database = os.getenv("SUPABASE_DB_NAME", "postgres")
        
        jdbc_url = f"jdbc:postgresql://{host}:{port}/{database}"
        logger.info(f"JDBC URL: {jdbc_url}")
        return jdbc_url
    
    def extract_full(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> DataFrame:
        """
        Extract full dataset using Spark JDBC
        
        Args:
            start_date: Start date filter (YYYY-MM-DD)
            end_date: End date filter (YYYY-MM-DD)
            
        Returns:
            Spark DataFrame with raw data
        """
        logger.info("Extracting full dataset using Spark JDBC")
        
        # Build query with optional date filters
        query = "SELECT * FROM money_flow_events"
        
        filters = []
        if start_date:
            filters.append(f"settlement_date >= '{start_date}'")
        if end_date:
            filters.append(f"settlement_date <= '{end_date}'")
        
        if filters:
            query += " WHERE " + " AND ".join(filters)
        
        logger.info(f"Query: {query}")
        
        # Read using Spark JDBC without partitioning (transaction_id is UUID/string)
        # For large-scale production, partition by created_at timestamp instead
        df = self.spark.read.jdbc(
            url=self.jdbc_url,
            table=f"({query}) as subquery",
            properties=self.db_properties
        )
        
        record_count = df.count()
        logger.info(f"Extracted {record_count} records")
        
        return df
    
    def extract_incremental(
        self,
        last_checkpoint: Optional[str] = None
    ) -> DataFrame:
        """
        Extract incremental data using Spark JDBC
        
        Args:
            last_checkpoint: Last successful extraction timestamp
            
        Returns:
            Spark DataFrame with new/changed records
        """
        logger.info("Extracting incremental data using Spark JDBC")
        
        query = "SELECT * FROM money_flow_events"
        
        if last_checkpoint:
            query += f" WHERE created_at > '{last_checkpoint}'"
            logger.info(f"Filtering by created_at > {last_checkpoint}")
        
        df = self.spark.read.jdbc(
            url=self.jdbc_url,
            table=f"({query}) as subquery",
            properties=self.db_properties
        )
        
        record_count = df.count()
        logger.info(f"Extracted {record_count} incremental records")
        
        return df
    
    def extract_by_date_range(
        self,
        start_date: str,
        end_date: str,
        partition_column: str = "settlement_date"
    ) -> DataFrame:
        """
        Extract data for a specific date range with automatic partitioning
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            partition_column: Column to use for partitioning
            
        Returns:
            Partitioned Spark DataFrame
        """
        logger.info(f"Extracting data from {start_date} to {end_date}")
        
        query = f"""
            SELECT * FROM money_flow_events
            WHERE settlement_date >= '{start_date}'
            AND settlement_date <= '{end_date}'
        """
        
        # Use date-based partitioning for efficient parallel reads
        df = self.spark.read.jdbc(
            url=self.jdbc_url,
            table=f"({query}) as subquery",
            properties=self.db_properties,
            predicates=[
                f"settlement_date >= '{start_date}' AND settlement_date < '{start_date}'::date + interval '1 month'",
                f"settlement_date >= '{start_date}'::date + interval '1 month'"
            ]
        )
        
        record_count = df.count()
        logger.info(f"Extracted {record_count} records for date range")
        
        return df
    
    def extract_dimension(self, table_name: str) -> DataFrame:
        """
        Extract dimension table data
        
        Args:
            table_name: Name of the dimension table
            
        Returns:
            Spark DataFrame with dimension data
        """
        logger.info(f"Extracting dimension table: {table_name}")
        
        df = self.spark.read.jdbc(
            url=self.jdbc_url,
            table=table_name,
            properties=self.db_properties
        )
        
        record_count = df.count()
        logger.info(f"Extracted {record_count} records from {table_name}")
        
        return df

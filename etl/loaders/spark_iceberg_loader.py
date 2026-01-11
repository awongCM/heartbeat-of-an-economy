"""
Spark-based Iceberg loader for large-scale processing
Loads Spark DataFrames into Apache Iceberg tables
"""

from typing import Optional
from loguru import logger
from pyspark.sql import DataFrame, SparkSession


class SparkIcebergLoader:
    """Loads Spark DataFrames into Iceberg tables"""
    
    def __init__(self, spark: SparkSession):
        self.spark = spark
        self.namespace = "heartbeat_economy"
        self.catalog = "iceberg"
    
    def _get_table_identifier(self, table_name: str) -> str:
        """Get fully qualified table identifier"""
        return f"{self.catalog}.{self.namespace}.{table_name}"
    
    def load_fact_money_flow(
        self, 
        data: DataFrame,
        write_mode: str = "append"
    ):
        """
        Load data into fact_money_flow table using Spark
        
        Args:
            data: Spark DataFrame to load
            write_mode: Write mode (append, overwrite)
        """
        table_identifier = self._get_table_identifier("fact_money_flow")
        
        logger.info(f"Loading data to {table_identifier} using Spark")
        logger.info(f"Write mode: {write_mode}")
        
        record_count = data.count()
        logger.info(f"Records to load: {record_count}")
        
        if record_count == 0:
            logger.warning("No records to load")
            return
        
        # Write to Iceberg table with partitioning
        # Partition by settlement_date (already defined in table DDL)
        data.writeTo(table_identifier) \
            .option("write.format.default", "parquet") \
            .option("write.parquet.compression-codec", "snappy") \
            .using("iceberg") \
            .append() if write_mode == "append" else data.writeTo(table_identifier).overwritePartitions()
        
        logger.info(f"Successfully loaded {record_count} records to {table_identifier}")
    
    def load_snapshot_sector_daily(
        self, 
        data: DataFrame,
        write_mode: str = "append"
    ):
        """
        Load data into snapshot_sector_daily table
        
        Args:
            data: Spark DataFrame to load
            write_mode: Write mode (append, overwrite)
        """
        table_identifier = self._get_table_identifier("snapshot_sector_daily")
        
        logger.info(f"Loading data to {table_identifier}")
        record_count = data.count()
        
        if record_count == 0:
            logger.warning("No records to load")
            return
        
        data.writeTo(table_identifier) \
            .option("write.format.default", "parquet") \
            .option("write.parquet.compression-codec", "snappy") \
            .using("iceberg") \
            .append() if write_mode == "append" else data.writeTo(table_identifier).overwritePartitions()
        
        logger.info(f"Successfully loaded {record_count} records")
    
    def load_snapshot_economy_daily(
        self, 
        data: DataFrame,
        write_mode: str = "append"
    ):
        """
        Load data into snapshot_economy_daily table
        
        Args:
            data: Spark DataFrame to load
            write_mode: Write mode (append, overwrite)
        """
        table_identifier = self._get_table_identifier("snapshot_economy_daily")
        
        logger.info(f"Loading data to {table_identifier}")
        record_count = data.count()
        
        if record_count == 0:
            logger.warning("No records to load")
            return
        
        data.writeTo(table_identifier) \
            .option("write.format.default", "parquet") \
            .option("write.parquet.compression-codec", "snappy") \
            .using("iceberg") \
            .append() if write_mode == "append" else data.writeTo(table_identifier).overwritePartitions()
        
        logger.info(f"Successfully loaded {record_count} records")
    
    def optimize_table(self, table_name: str):
        """
        Optimize Iceberg table (rewrite small files, expire snapshots)
        
        Args:
            table_name: Name of the table to optimize
        """
        table_identifier = self._get_table_identifier(table_name)
        
        logger.info(f"Optimizing table: {table_identifier}")
        
        # Rewrite small files
        self.spark.sql(f"""
            CALL {self.catalog}.system.rewrite_data_files(
                table => '{self.namespace}.{table_name}',
                strategy => 'binpack',
                options => map('min-input-files', '2')
            )
        """)
        
        logger.info(f"Table optimization complete for {table_identifier}")
    
    def expire_snapshots(
        self, 
        table_name: str, 
        older_than_days: int = 7
    ):
        """
        Expire old snapshots to save storage
        
        Args:
            table_name: Name of the table
            older_than_days: Expire snapshots older than this many days
        """
        table_identifier = self._get_table_identifier(table_name)
        
        logger.info(f"Expiring snapshots older than {older_than_days} days for {table_identifier}")
        
        self.spark.sql(f"""
            CALL {self.catalog}.system.expire_snapshots(
                table => '{self.namespace}.{table_name}',
                older_than => TIMESTAMP '{older_than_days} days ago',
                retain_last => 5
            )
        """)
        
        logger.info("Snapshot expiration complete")
    
    def get_table_stats(self, table_name: str) -> dict:
        """
        Get statistics about an Iceberg table
        
        Args:
            table_name: Name of the table
            
        Returns:
            Dictionary with table statistics
        """
        table_identifier = self._get_table_identifier(table_name)
        
        # Get record count
        count = self.spark.table(table_identifier).count()
        
        # Get snapshot info
        snapshots = self.spark.sql(f"""
            SELECT * FROM {self.catalog}.{self.namespace}.{table_name}.snapshots
            ORDER BY committed_at DESC
            LIMIT 5
        """).collect()
        
        return {
            "table": table_identifier,
            "record_count": count,
            "snapshot_count": len(snapshots),
            "latest_snapshot": snapshots[0] if snapshots else None
        }

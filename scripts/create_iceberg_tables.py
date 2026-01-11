"""
Create all Iceberg tables for the lakehouse
"""
import os
from pyiceberg.catalog import load_catalog
from pyiceberg.schema import Schema
from pyiceberg.types import (
    NestedField, StringType, TimestampType, DateType, 
    DecimalType, BooleanType
)
from pyiceberg.partitioning import PartitionSpec, PartitionField
from pyiceberg.transforms import DayTransform
from loguru import logger


def get_catalog():
    """Load Iceberg catalog"""
    return load_catalog("default", **{
        "type": "rest",
        "uri": os.getenv("ICEBERG_CATALOG_URI", "http://localhost:8181"),
        "s3.endpoint": os.getenv("S3_ENDPOINT", "http://localhost:9000"),
        "s3.access-key-id": os.getenv("S3_ACCESS_KEY", "minioadmin"),
        "s3.secret-access-key": os.getenv("S3_SECRET_KEY", "minioadmin"),
        "warehouse": "s3://warehouse/"
    })


def create_namespace(catalog, namespace: str):
    """Create namespace if it doesn't exist"""
    try:
        catalog.create_namespace(namespace)
        logger.info(f"✓ Created namespace: {namespace}")
    except Exception as e:
        logger.info(f"Namespace already exists: {namespace}")


def create_fact_money_flow_table(catalog):
    """Create fact_money_flow table with full 33-field enriched schema"""
    
    schema = Schema(
        # Core identifiers
        NestedField(1, "event_id", StringType(), required=True),
        NestedField(2, "transaction_id", StringType(), required=True),
        
        # Temporal
        NestedField(3, "event_timestamp", TimestampType(), required=True),
        NestedField(4, "settlement_date", DateType(), required=True),
        NestedField(5, "ingestion_timestamp", TimestampType(), required=True),
        
        # Amount
        NestedField(6, "amount", DecimalType(18, 2), required=True),
        NestedField(7, "currency", StringType(), required=True),
        
        # Source entity (denormalized)
        NestedField(8, "source_entity_id", StringType(), required=False),
        NestedField(9, "source_entity_type", StringType(), required=True),
        NestedField(10, "source_sector_id", StringType(), required=False),
        NestedField(11, "source_sector_code", StringType(), required=False),
        NestedField(12, "source_sector_name", StringType(), required=False),
        NestedField(13, "source_sector_type", StringType(), required=False),
        
        # Target entity (denormalized)
        NestedField(14, "target_entity_id", StringType(), required=False),
        NestedField(15, "target_entity_type", StringType(), required=True),
        NestedField(16, "target_sector_id", StringType(), required=False),
        NestedField(17, "target_sector_code", StringType(), required=False),
        NestedField(18, "target_sector_name", StringType(), required=False),
        NestedField(19, "target_sector_type", StringType(), required=False),
        
        # Classification
        NestedField(20, "flow_type", StringType(), required=True),
        NestedField(21, "payment_channel", StringType(), required=False),
        NestedField(22, "is_domestic", BooleanType(), required=True),
        NestedField(23, "source_country_code", StringType(), required=False),
        NestedField(24, "target_country_code", StringType(), required=False),
        
        # Policy context (denormalized)
        NestedField(25, "policy_event_id", StringType(), required=False),
        NestedField(26, "policy_event_code", StringType(), required=False),
        NestedField(27, "policy_event_name", StringType(), required=False),
        
        # Status and metadata
        NestedField(28, "status", StringType(), required=False),
        NestedField(29, "description", StringType(), required=False),
        NestedField(30, "metadata", StringType(), required=False),
        
        # ETL metadata
        NestedField(31, "source_system", StringType(), required=False),
        NestedField(32, "etl_batch_id", StringType(), required=False),
        NestedField(33, "etl_timestamp", TimestampType(), required=False),
    )
    
    # Partition by day of settlement_date
    partition_spec = PartitionSpec(
        PartitionField(source_id=4, field_id=1000, transform=DayTransform(), name="settlement_date_day")
    )
    
    try:
        table = catalog.create_table(
            identifier="heartbeat_economy.fact_money_flow",
            schema=schema,
            partition_spec=partition_spec,
            properties={
                "write.format.default": "parquet",
                "write.parquet.compression-codec": "snappy",
                "format-version": "2",
            }
        )
        logger.info("✓ Created table: heartbeat_economy.fact_money_flow")
        return table
    except Exception as e:
        logger.error(f"Failed to create fact_money_flow table: {e}")
        raise


def main():
    """Create all Iceberg tables"""
    logger.info("Starting Iceberg table creation...")
    
    # Load catalog
    catalog = get_catalog()
    logger.info("✓ Catalog loaded successfully")
    
    # Create namespace
    create_namespace(catalog, "heartbeat_economy")
    
    # Create fact_money_flow table
    create_fact_money_flow_table(catalog)
    
    # List tables
    tables = catalog.list_tables("heartbeat_economy")
    logger.info(f"Tables in heartbeat_economy:")
    for table in tables:
        logger.info(f"  - {table}")
    
    print("\n✓ All tables created successfully!")


if __name__ == "__main__":
    main()

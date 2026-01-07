"""
Create Iceberg fact_money_flow table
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

# Load catalog
catalog = load_catalog("default", **{
    "type": "rest",
    "uri": os.getenv("ICEBERG_CATALOG_URI", "http://localhost:8181"),
    "warehouse": "s3://warehouse/"
})

# Create namespace if doesn't exist
try:
    catalog.create_namespace("heartbeat_economy")
    logger.info("Created namespace: heartbeat_economy")
except Exception as e:
    logger.info(f"Namespace already exists: {e}")

# Define schema
schema = Schema(
    NestedField(1, "event_id", StringType(), required=True),
    NestedField(2, "transaction_id", StringType(), required=True),
    NestedField(3, "event_timestamp", TimestampType(), required=True),
    NestedField(4, "settlement_date", DateType(), required=True),
    NestedField(5, "ingestion_timestamp", TimestampType(), required=True),
    NestedField(6, "amount", DecimalType(18, 2), required=True),
    NestedField(7, "currency", StringType(), required=True),
    NestedField(8, "source_entity_id", StringType(), required=False),
    NestedField(9, "source_entity_type", StringType(), required=True),
    NestedField(10, "source_sector_id", StringType(), required=False),
    NestedField(11, "source_sector_code", StringType(), required=False),
    NestedField(12, "source_sector_name", StringType(), required=False),
    NestedField(13, "source_sector_type", StringType(), required=False),
    NestedField(14, "target_entity_id", StringType(), required=False),
    NestedField(15, "target_entity_type", StringType(), required=True),
    NestedField(16, "target_sector_id", StringType(), required=False),
    NestedField(17, "target_sector_code", StringType(), required=False),
    NestedField(18, "target_sector_name", StringType(), required=False),
    NestedField(19, "target_sector_type", StringType(), required=False),
    NestedField(20, "flow_type", StringType(), required=True),
    NestedField(21, "payment_channel", StringType(), required=False),
    NestedField(22, "is_domestic", BooleanType(), required=True),
    NestedField(23, "source_country_code", StringType(), required=False),
    NestedField(24, "target_country_code", StringType(), required=False),
    NestedField(25, "policy_event_id", StringType(), required=False),
    NestedField(26, "policy_event_code", StringType(), required=False),
    NestedField(27, "policy_event_name", StringType(), required=False),
    NestedField(28, "status", StringType(), required=False),
    NestedField(29, "description", StringType(), required=False),
    NestedField(30, "metadata", StringType(), required=False),
    NestedField(31, "source_system", StringType(), required=False),
    NestedField(32, "etl_batch_id", StringType(), required=False),
    NestedField(33, "etl_timestamp", TimestampType(), required=False),
)

# Define partition spec (partition by day of settlement_date)
partition_spec = PartitionSpec(
    PartitionField(source_id=4, field_id=1000, transform=DayTransform(), name="settlement_date_day")
)

# Create table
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
    print("✓ Table created successfully!")
except Exception as e:
    logger.error(f"Failed to create table: {e}")
    print(f"✗ Error: {e}")
    raise

"""
Iceberg data loader
Loads transformed data into Apache Iceberg tables
"""

import os
from typing import Dict
import pandas as pd
from loguru import logger
from pyiceberg.catalog import load_catalog
from pyiceberg.table import Table


class IcebergLoader:
    """Loads data into Iceberg tables"""
    
    def __init__(self):
        # Initialize Iceberg catalog
        catalog_uri = os.getenv("ICEBERG_CATALOG_URI", "http://localhost:8181")
        warehouse = os.getenv("ICEBERG_WAREHOUSE", "s3://warehouse/heartbeat")
        
        self.catalog = load_catalog(
            "rest",
            uri=catalog_uri,
            warehouse=warehouse,
            # S3 configuration for MinIO (using PyIceberg property names)
            **{
                "s3.endpoint": os.getenv("MINIO_ENDPOINT", "http://localhost:9000"),
                "s3.access-key-id": os.getenv("AWS_ACCESS_KEY_ID", "minioadmin"),
                "s3.secret-access-key": os.getenv("AWS_SECRET_ACCESS_KEY", "minioadmin"),
                "s3.region": os.getenv("AWS_REGION", "us-east-1"),
            }
        )
        
        self.namespace = "heartbeat_economy"
    
    def load_fact_money_flow(self, data: pd.DataFrame):
        """
        Load data into fact_money_flow table with full 33-field enriched schema
        
        Args:
            data: Transformed DataFrame to load
        """
        if data.empty:
            logger.warning("No data to load")
            return
        
        logger.info(f"Loading {len(data)} records to fact_money_flow")
        
        try:
            # Get or create table
            table = self._get_or_create_table("fact_money_flow")
            
            # Get Iceberg table schema
            iceberg_schema = table.schema()
            iceberg_column_names = [field.name for field in iceberg_schema.fields]
            
            # Filter and reorder data to match Iceberg schema
            available_columns = [col for col in iceberg_column_names if col in data.columns]
            data_filtered = data[available_columns].copy()
            
            # Convert pandas DataFrame to PyArrow table with proper schema
            import pyarrow as pa
            import pyarrow.compute as pc
            from decimal import Decimal
            
            # Convert amount to Decimal with proper precision (18, 2)
            if 'amount' in data_filtered.columns:
                data_filtered['amount'] = data_filtered['amount'].apply(
                    lambda x: Decimal(str(round(float(x), 2))) if pd.notnull(x) else None
                )
            
            # Convert to Arrow with explicit schema to enforce nullability
            arrow_schema_fields = []
            for field in iceberg_schema.fields:
                if field.name in data_filtered.columns:
                    # Map Iceberg types to PyArrow types
                    if str(field.field_type).startswith('decimal'):
                        arrow_type = pa.decimal128(18, 2)
                    elif str(field.field_type) == 'timestamp':
                        arrow_type = pa.timestamp('us')
                    elif str(field.field_type) == 'date':
                        arrow_type = pa.date32()
                    elif str(field.field_type) == 'boolean':
                        arrow_type = pa.bool_()
                    elif str(field.field_type) == 'string':
                        arrow_type = pa.string()
                    else:
                        arrow_type = pa.string()  # Default
                    
                    # Set nullable based on field requirement
                    nullable = not field.required
                    arrow_schema_fields.append(pa.field(field.name, arrow_type, nullable=nullable))
            
            target_schema = pa.schema(arrow_schema_fields)
            
            # Convert to Arrow table
            arrow_table = pa.Table.from_pandas(data_filtered, schema=target_schema, safe=False)
            
            # Write data (append mode)
            table.append(arrow_table)
            
            logger.info(f"Successfully loaded {len(data)} records")
            
        except Exception as e:
            logger.error(f"Failed to load data: {e}")
            raise
            raise
    
    def load_dimension(self, dimension_name: str, data: pd.DataFrame):
        """
        Load data into a dimension table
        
        Args:
            dimension_name: Name of dimension (e.g., 'dim_sector')
            data: DataFrame to load
        """
        if data.empty:
            logger.warning(f"No data to load for {dimension_name}")
            return
        
        logger.info(f"Loading {len(data)} records to {dimension_name}")
        
        try:
            table = self._get_or_create_table(dimension_name)
            
            # For dimensions, we might want to overwrite or upsert
            # For now, using append
            table.append(data)
            
            logger.info(f"Successfully loaded {len(data)} records to {dimension_name}")
            
        except Exception as e:
            logger.error(f"Failed to load dimension {dimension_name}: {e}")
            raise
    
    def load_snapshot(self, snapshot_name: str, data: pd.DataFrame):
        """
        Load data into a snapshot table
        
        Args:
            snapshot_name: Name of snapshot table
            data: DataFrame to load
        """
        if data.empty:
            logger.warning(f"No data to load for {snapshot_name}")
            return
        
        logger.info(f"Loading {len(data)} records to {snapshot_name}")
        
        try:
            table = self._get_or_create_table(snapshot_name)
            table.append(data)
            
            logger.info(f"Successfully loaded {len(data)} records to {snapshot_name}")
            
        except Exception as e:
            logger.error(f"Failed to load snapshot {snapshot_name}: {e}")
            raise
    
    def _get_or_create_table(self, table_name: str) -> Table:
        """Get existing table or create if not exists"""
        
        full_table_name = f"{self.namespace}.{table_name}"
        
        try:
            return self.catalog.load_table(full_table_name)
        except Exception:
            logger.warning(f"Table {full_table_name} not found, would need to create")
            # In practice, tables should be created separately via DDL
            raise

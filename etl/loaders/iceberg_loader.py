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
            warehouse=warehouse
        )
        
        self.namespace = "heartbeat_economy"
    
    def load_fact_money_flow(self, data: pd.DataFrame):
        """
        Load data into fact_money_flow table
        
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
            
            # Write data (append mode)
            table.append(data)
            
            logger.info(f"Successfully loaded {len(data)} records")
            
        except Exception as e:
            logger.error(f"Failed to load data: {e}")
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

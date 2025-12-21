"""
Money flow transformer
Transforms raw money flow events into Iceberg schema
"""

from datetime import datetime
from typing import Dict
import pandas as pd
from loguru import logger


class MoneyFlowTransformer:
    """Transforms money flow events for Iceberg"""
    
    def __init__(self):
        self.ingestion_timestamp = datetime.now()
    
    def transform(self, raw_data: pd.DataFrame) -> pd.DataFrame:
        """
        Transform raw money flow events
        
        Args:
            raw_data: Raw data from Supabase
            
        Returns:
            Transformed DataFrame ready for Iceberg
        """
        if raw_data.empty:
            return pd.DataFrame()
        
        logger.info(f"Transforming {len(raw_data)} records")
        
        df = raw_data.copy()
        
        # Add ingestion timestamp
        df["ingestion_timestamp"] = self.ingestion_timestamp
        
        # Add source system
        df["source_system"] = "supabase"
        
        # Convert timestamps
        df["event_timestamp"] = pd.to_datetime(df["event_timestamp"])
        df["settlement_date"] = pd.to_datetime(df["settlement_date"]).dt.date
        
        # Flatten nested structures if needed
        # TODO: Handle JSONB metadata field
        
        # Ensure data types
        df["amount"] = df["amount"].astype(float)
        df["is_domestic"] = df["is_domestic"].astype(bool)
        
        # Add derived fields
        df = self._add_derived_fields(df)
        
        # Deduplicate
        df = self._deduplicate(df)
        
        logger.info(f"Transformed {len(df)} records")
        
        return df
    
    def _add_derived_fields(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add derived/calculated fields"""
        
        # TODO: Add any derived calculations
        # Example: flow_direction, net_flow_indicator, etc.
        
        return df
    
    def _deduplicate(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicate records"""
        
        original_count = len(df)
        
        df = df.drop_duplicates(
            subset=["transaction_id", "settlement_date"],
            keep="last"
        )
        
        duplicates_removed = original_count - len(df)
        
        if duplicates_removed > 0:
            logger.warning(f"Removed {duplicates_removed} duplicate records")
        
        return df

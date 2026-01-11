"""
Money flow transformer
Transforms raw money flow events into enriched Iceberg schema with dimension denormalization
"""

from datetime import datetime
from typing import Dict, Optional
import pandas as pd
from loguru import logger


class MoneyFlowTransformer:
    """Transforms money flow events for Iceberg with dimension enrichment"""
    
    def __init__(self, supabase_client=None):
        self.ingestion_timestamp = datetime.now()
        self.supabase = supabase_client
        self.dim_sectors_cache = None
        self.dim_policy_events_cache = None
    
    def transform(self, raw_data: pd.DataFrame) -> pd.DataFrame:
        """
        Transform raw money flow events with dimension enrichment
        
        Args:
            raw_data: Raw data from Supabase
            
        Returns:
            Transformed DataFrame ready for Iceberg with enriched dimensions
        """
        if raw_data.empty:
            return pd.DataFrame()
        
        logger.info(f"Transforming {len(raw_data)} records")
        
        df = raw_data.copy()
        
        # Add ETL metadata (required fields)
        df["ingestion_timestamp"] = pd.Timestamp(self.ingestion_timestamp)
        df["source_system"] = "supabase"
        df["etl_timestamp"] = pd.Timestamp(self.ingestion_timestamp)
        df["etl_batch_id"] = f"batch_{self.ingestion_timestamp.strftime('%Y%m%d_%H%M%S')}"
        
        # Convert timestamps to proper datetime types
        df["event_timestamp"] = pd.to_datetime(df["event_timestamp"])
        if "created_at" in df.columns:
            df["created_at"] = pd.to_datetime(df["created_at"])
        
        # Convert settlement_date to proper date type
        df["settlement_date"] = pd.to_datetime(df["settlement_date"])
        
        # Ensure required numeric fields
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
        
        # Ensure required boolean fields
        df["is_domestic"] = df["is_domestic"].astype(bool)
        
        # Fill required string fields
        required_string_fields = ["event_id", "transaction_id", "currency", "flow_type", 
                                  "source_entity_type", "target_entity_type"]
        for field in required_string_fields:
            if field in df.columns:
                df[field] = df[field].astype(str)
        
        # Enrich with dimension data
        df = self._enrich_with_dimensions(df)
        
        # Add country codes from is_domestic flag and foreign entity lookup
        df = self._add_country_codes(df)
        
        # Deduplicate
        df = self._deduplicate(df)
        
        logger.info(f"Transformed {len(df)} records")
        
        return df
    
    def _load_dimension_caches(self):
        """Load dimension tables into memory for lookups"""
        if not self.supabase:
            logger.warning("No Supabase client provided, dimension enrichment will be limited")
            return
        
        try:
            # Load sectors dimension
            if self.dim_sectors_cache is None:
                sectors_data = self.supabase.table("dim_sectors").select("*").execute()
                self.dim_sectors_cache = pd.DataFrame(sectors_data.data)
                logger.info(f"Loaded {len(self.dim_sectors_cache)} sectors into cache")
            
            # Load policy events dimension
            if self.dim_policy_events_cache is None:
                policy_data = self.supabase.table("dim_policy_events").select("*").execute()
                self.dim_policy_events_cache = pd.DataFrame(policy_data.data)
                logger.info(f"Loaded {len(self.dim_policy_events_cache)} policy events into cache")
                
        except Exception as e:
            logger.warning(f"Failed to load dimension caches: {e}")
    
    def _enrich_with_dimensions(self, df: pd.DataFrame) -> pd.DataFrame:
        """Enrich with dimension attributes (denormalization)"""
        
        # Load dimension caches if available
        self._load_dimension_caches()
        
        # Enrich with source sector attributes
        df = self._enrich_sector_attributes(df, "source")
        
        # Enrich with target sector attributes
        df = self._enrich_sector_attributes(df, "target")
        
        # Enrich with policy event attributes
        df = self._enrich_policy_attributes(df)
        
        return df
    
    def _enrich_sector_attributes(self, df: pd.DataFrame, prefix: str) -> pd.DataFrame:
        """
        Enrich with sector dimension attributes
        
        Args:
            df: DataFrame to enrich
            prefix: 'source' or 'target'
        """
        sector_id_col = f"{prefix}_sector_id"
        
        # Initialize enriched columns
        df[f"{prefix}_sector_code"] = None
        df[f"{prefix}_sector_name"] = None
        df[f"{prefix}_sector_type"] = None
        
        if self.dim_sectors_cache is not None and not self.dim_sectors_cache.empty:
            # Merge with dimension cache
            sector_mapping = self.dim_sectors_cache.rename(columns={
                "sector_id": sector_id_col,
                "sector_code": f"{prefix}_sector_code",
                "sector_name": f"{prefix}_sector_name",
                "sector_type": f"{prefix}_sector_type"
            })[[sector_id_col, f"{prefix}_sector_code", f"{prefix}_sector_name", f"{prefix}_sector_type"]]
            
            df = df.merge(
                sector_mapping,
                on=sector_id_col,
                how="left",
                suffixes=("", "_new")
            )
            
            # Drop duplicate columns from merge
            for col in [f"{prefix}_sector_code_new", f"{prefix}_sector_name_new", f"{prefix}_sector_type_new"]:
                if col in df.columns:
                    df[f"{prefix}_sector_code"] = df[col].fillna(df[f"{prefix}_sector_code"])
                    df = df.drop(columns=[col])
        
        return df
    
    def _enrich_policy_attributes(self, df: pd.DataFrame) -> pd.DataFrame:
        """Enrich with policy event dimension attributes"""
        
        # Initialize enriched columns
        df["policy_event_code"] = None
        df["policy_event_name"] = None
        
        if self.dim_policy_events_cache is not None and not self.dim_policy_events_cache.empty:
            # Merge with dimension cache (using correct column names: event_code, event_name)
            policy_mapping = self.dim_policy_events_cache[[
                "policy_event_id", "event_code", "event_name"
            ]].rename(columns={
                "event_code": "policy_event_code",
                "event_name": "policy_event_name"
            })
            
            df = df.merge(
                policy_mapping,
                on="policy_event_id",
                how="left",
                suffixes=("", "_new")
            )
            
            # Drop duplicate columns from merge
            for col in ["policy_event_code_new", "policy_event_name_new"]:
                if col in df.columns:
                    base_col = col.replace("_new", "")
                    df[base_col] = df[col].fillna(df[base_col])
                    df = df.drop(columns=[col])
        
        return df
    
    def _add_country_codes(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add source and target country codes based on domestic flag and entity types"""
        
        # Default: domestic transactions have LOCAL country code
        df["source_country_code"] = df.apply(
            lambda row: "LOCAL" if row["is_domestic"] else (
                "FOREIGN" if row["source_entity_type"] == "foreign" else "LOCAL"
            ),
            axis=1
        )
        
        df["target_country_code"] = df.apply(
            lambda row: "LOCAL" if row["is_domestic"] else (
                "FOREIGN" if row["target_entity_type"] == "foreign" else "LOCAL"
            ),
            axis=1
        )
        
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

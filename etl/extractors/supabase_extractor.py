"""
Supabase data extractor
Extracts money flow events and related data from Supabase
"""

import os
from typing import List, Dict, Optional
from datetime import datetime
import pandas as pd
from loguru import logger
from supabase import create_client, Client


class SupabaseExtractor:
    """Extracts data from Supabase"""
    
    def __init__(self):
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")
        
        if not supabase_url or not supabase_key:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set")
        
        self.client: Client = create_client(supabase_url, supabase_key)
        self.batch_size = int(os.getenv("ETL_BATCH_SIZE", "10000"))
    
    def extract_full(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Extract full dataset within date range
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            DataFrame containing money flow events
        """
        logger.info("Extracting full dataset from Supabase")
        
        query = self.client.table("money_flow_events").select("*")
        
        if start_date:
            query = query.gte("settlement_date", start_date)
        if end_date:
            query = query.lte("settlement_date", end_date)
        
        # Execute query with pagination
        all_data = []
        offset = 0
        
        while True:
            response = query.range(offset, offset + self.batch_size - 1).execute()
            
            if not response.data:
                break
            
            all_data.extend(response.data)
            offset += self.batch_size
            
            logger.info(f"Extracted {len(all_data)} records so far...")
            
            if len(response.data) < self.batch_size:
                break
        
        df = pd.DataFrame(all_data)
        logger.info(f"Extracted total of {len(df)} records")
        
        return df
    
    def extract_incremental(
        self,
        last_checkpoint: Optional[datetime] = None
    ) -> pd.DataFrame:
        """
        Extract only new/changed records since last checkpoint
        
        Args:
            last_checkpoint: Timestamp of last successful extraction
            
        Returns:
            DataFrame containing new money flow events
        """
        logger.info("Extracting incremental data from Supabase")
        
        if last_checkpoint is None:
            logger.warning("No checkpoint provided, extracting all data")
            return self.extract_full()
        
        query = (
            self.client.table("money_flow_events")
            .select("*")
            .gte("created_at", last_checkpoint.isoformat())
            .order("created_at", desc=False)
        )
        
        response = query.execute()
        df = pd.DataFrame(response.data)
        
        logger.info(f"Extracted {len(df)} new records since {last_checkpoint}")
        
        return df
    
    def extract_dimensions(self) -> Dict[str, pd.DataFrame]:
        """
        Extract dimension tables
        
        Returns:
            Dictionary mapping dimension name to DataFrame
        """
        logger.info("Extracting dimension tables")
        
        dimensions = {}
        
        # Extract sectors
        sectors = self.client.table("dim_sectors").select("*").execute()
        dimensions["sectors"] = pd.DataFrame(sectors.data)
        
        # Extract countries
        countries = self.client.table("dim_countries").select("*").execute()
        dimensions["countries"] = pd.DataFrame(countries.data)
        
        # Extract policy events
        policies = self.client.table("dim_policy_events").select("*").execute()
        dimensions["policy_events"] = pd.DataFrame(policies.data)
        
        logger.info(f"Extracted {len(dimensions)} dimension tables")
        
        return dimensions

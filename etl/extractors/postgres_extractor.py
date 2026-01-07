"""
PostgreSQL data extractor
Extracts money flow events and related data from local PostgreSQL
"""

import os
from typing import Optional, Dict
from datetime import datetime
import pandas as pd
from loguru import logger
import psycopg2
from psycopg2.extras import RealDictCursor


class PostgresExtractor:
    """Extracts data from PostgreSQL database"""
    
    def __init__(self):
        self.db_host = os.getenv("DB_HOST", "localhost")
        self.db_port = os.getenv("DB_PORT", "5433")
        self.db_name = os.getenv("DB_NAME", "heartbeat_economy")
        self.db_user = os.getenv("DB_USER", "postgres")
        self.db_password = os.getenv("DB_PASSWORD", "postgres")
        self.batch_size = int(os.getenv("ETL_BATCH_SIZE", "10000"))
        
        logger.info(f"PostgreSQL extractor configured for {self.db_host}:{self.db_port}/{self.db_name}")
    
    def _get_connection(self):
        """Create database connection"""
        return psycopg2.connect(
            host=self.db_host,
            port=self.db_port,
            dbname=self.db_name,
            user=self.db_user,
            password=self.db_password,
            cursor_factory=RealDictCursor
        )
    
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
        logger.info("Extracting full dataset from PostgreSQL")
        
        query = "SELECT * FROM money_flow_events WHERE 1=1"
        params = []
        
        if start_date:
            query += " AND settlement_date >= %s"
            params.append(start_date)
        if end_date:
            query += " AND settlement_date <= %s"
            params.append(end_date)
        
        query += " ORDER BY settlement_date, event_timestamp"
        
        conn = self._get_connection()
        try:
            df = pd.read_sql_query(query, conn, params=params if params else None)
            logger.info(f"Extracted total of {len(df)} records")
            return df
        finally:
            conn.close()
    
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
        logger.info("Extracting incremental data from PostgreSQL")
        
        if last_checkpoint is None:
            logger.warning("No checkpoint provided, extracting all data")
            return self.extract_full()
        
        query = """
            SELECT * FROM money_flow_events
            WHERE created_at > %s
            ORDER BY created_at, settlement_date
        """
        
        conn = self._get_connection()
        try:
            df = pd.read_sql_query(query, conn, params=(last_checkpoint,))
            logger.info(f"Extracted {len(df)} new records since {last_checkpoint}")
            return df
        finally:
            conn.close()
    
    def extract_dimensions(self) -> Dict[str, pd.DataFrame]:
        """
        Extract dimension tables
        
        Returns:
            Dictionary mapping dimension name to DataFrame
        """
        logger.info("Extracting dimension tables")
        
        dimensions = {}
        conn = self._get_connection()
        
        try:
            # Extract sectors
            dimensions["sectors"] = pd.read_sql_query(
                "SELECT * FROM dim_sectors ORDER BY sector_id",
                conn
            )
            
            # Extract countries
            dimensions["countries"] = pd.read_sql_query(
                "SELECT * FROM dim_countries ORDER BY country_id",
                conn
            )
            
            # Extract policy events
            dimensions["policy_events"] = pd.read_sql_query(
                "SELECT * FROM dim_policy_events ORDER BY event_date",
                conn
            )
            
            logger.info(f"Extracted {len(dimensions)} dimension tables")
            
            return dimensions
        finally:
            conn.close()

"""
Database writer for synthetic data generation
Handles batch inserts to Supabase/PostgreSQL
"""

import os
from typing import List, Dict, Any
from loguru import logger
from supabase import create_client, Client
import psycopg2
from psycopg2.extras import execute_batch


class DatabaseWriter:
    """Writes generated data to database"""
    
    def __init__(self, use_supabase: bool = True):
        """
        Initialize database writer
        
        Args:
            use_supabase: If True, use Supabase client; if False, use PostgreSQL directly
        """
        self.use_supabase = use_supabase
        
        if use_supabase:
            supabase_url = os.getenv("SUPABASE_URL")
            supabase_key = os.getenv("SUPABASE_KEY")
            
            if not supabase_url or not supabase_key:
                raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set")
            
            self.client: Client = create_client(supabase_url, supabase_key)
            logger.info("Using Supabase client for data writes")
        else:
            self.db_config = {
                "host": os.getenv("DB_HOST", "localhost"),
                "port": os.getenv("DB_PORT", "5433"),
                "dbname": os.getenv("DB_NAME", "heartbeat_economy"),
                "user": os.getenv("DB_USER", "postgres"),
                "password": os.getenv("DB_PASSWORD", "postgres")
            }
            logger.info(f"Using PostgreSQL direct connection to {self.db_config['host']}:{self.db_config['port']}")
        
        self.batch_size = int(os.getenv("DB_BATCH_SIZE", "1000"))
    
    def _get_connection(self):
        """Get PostgreSQL connection (for non-Supabase mode)"""
        return psycopg2.connect(**self.db_config)
    
    def insert_households(self, households: List[Dict[str, Any]]) -> int:
        """
        Insert households in batches
        
        Args:
            households: List of household dictionaries
            
        Returns:
            Number of records inserted
        """
        if not households:
            return 0
        
        logger.info(f"Inserting {len(households)} households...")
        
        # Filter to schema columns only
        schema_columns = [
            "household_code", "sector_id", "income_bracket", 
            "num_members", "location"
        ]
        filtered_households = [
            {col: h.get(col) for col in schema_columns}
            for h in households
        ]
        
        if self.use_supabase:
            return self._insert_supabase_batch("households", filtered_households)
        else:
            return self._insert_postgres_batch("households", filtered_households, schema_columns)
    
    def insert_businesses(self, businesses: List[Dict[str, Any]]) -> int:
        """
        Insert businesses in batches
        
        Args:
            businesses: List of business dictionaries
            
        Returns:
            Number of records inserted
        """
        if not businesses:
            return 0
        
        logger.info(f"Inserting {len(businesses)} businesses...")
        
        # Filter to schema columns only
        schema_columns = [
            "business_code", "business_name", "sector_id", "industry",
            "size_category", "is_exporter", "is_importer"
        ]
        filtered_businesses = [
            {col: b.get(col) for col in schema_columns}
            for b in businesses
        ]
        
        if self.use_supabase:
            return self._insert_supabase_batch("businesses", filtered_businesses)
        else:
            return self._insert_postgres_batch("businesses", filtered_businesses, schema_columns)
    
    def insert_money_flow_events(self, events: List[Dict[str, Any]]) -> int:
        """
        Insert money flow events in batches
        
        Args:
            events: List of money flow event dictionaries
            
        Returns:
            Number of records inserted
        """
        if not events:
            return 0
        
        logger.info(f"Inserting {len(events)} money flow events...")
        
        if self.use_supabase:
            return self._insert_supabase_batch("money_flow_events", events)
        else:
            return self._insert_postgres_batch("money_flow_events", events, [
                "transaction_id", "event_timestamp", "settlement_date",
                "amount", "currency", "source_entity_id", "source_entity_type",
                "source_sector_id", "target_entity_id", "target_entity_type",
                "target_sector_id", "flow_type", "payment_channel", "is_domestic",
                "policy_event_id", "status", "description", "metadata"
            ])
    
    def _insert_supabase_batch(self, table: str, records: List[Dict[str, Any]]) -> int:
        """
        Insert records using Supabase client in batches
        
        Args:
            table: Table name
            records: List of record dictionaries
            
        Returns:
            Number of records inserted
        """
        total_inserted = 0
        
        for i in range(0, len(records), self.batch_size):
            batch = records[i:i + self.batch_size]
            
            try:
                response = self.client.table(table).insert(batch).execute()
                total_inserted += len(batch)
                
                if (i + self.batch_size) % (self.batch_size * 10) == 0:
                    logger.info(f"Inserted {total_inserted}/{len(records)} records into {table}")
            except Exception as e:
                logger.error(f"Failed to insert batch into {table}: {e}")
                raise
        
        logger.info(f"✓ Inserted {total_inserted} records into {table}")
        return total_inserted
    
    def _insert_postgres_batch(
        self, 
        table: str, 
        records: List[Dict[str, Any]], 
        columns: List[str]
    ) -> int:
        """
        Insert records using PostgreSQL execute_batch
        
        Args:
            table: Table name
            records: List of record dictionaries
            columns: List of column names in order
            
        Returns:
            Number of records inserted
        """
        if not records:
            return 0
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            # Build INSERT query
            placeholders = ", ".join(["%s"] * len(columns))
            query = f"""
                INSERT INTO {table} ({", ".join(columns)})
                VALUES ({placeholders})
                ON CONFLICT DO NOTHING
            """
            
            # Prepare data tuples
            data = [
                tuple(record.get(col) for col in columns)
                for record in records
            ]
            
            # Execute in batches
            execute_batch(cursor, query, data, page_size=self.batch_size)
            conn.commit()
            
            inserted_count = cursor.rowcount
            logger.info(f"✓ Inserted {inserted_count} records into {table}")
            
            return inserted_count
        except Exception as e:
            conn.rollback()
            logger.error(f"Failed to insert batch into {table}: {e}")
            raise
        finally:
            cursor.close()
            conn.close()

"""
Initialize Supabase Database
Runs migrations and sets up the initial schema
"""

import os
import sys
from pathlib import Path
from loguru import logger
from dotenv import load_dotenv
from supabase import create_client, Client
import psycopg2


def run_migrations():
    """Run SQL migration files against Supabase database"""
    load_dotenv()
    
    # Get database connection details
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME", "heartbeat_economy")
    db_user = os.getenv("DB_USER", "postgres")
    db_password = os.getenv("DB_PASSWORD", "postgres")
    
    logger.info("Connecting to database...")
    
    try:
        # Connect to database
        conn = psycopg2.connect(
            host=db_host,
            port=db_port,
            dbname=db_name,
            user=db_user,
            password=db_password
        )
        cursor = conn.cursor()
        
        logger.info("Connected successfully")
        
        # Get migration files
        migration_dir = Path("supabase/migrations")
        migration_files = sorted(migration_dir.glob("*.sql"))
        
        logger.info(f"Found {len(migration_files)} migration files")
        
        # Run each migration
        for migration_file in migration_files:
            logger.info(f"Running migration: {migration_file.name}")
            
            with open(migration_file, 'r') as f:
                sql = f.read()
            
            try:
                cursor.execute(sql)
                conn.commit()
                logger.info(f"✓ Migration {migration_file.name} completed")
            except Exception as e:
                logger.error(f"✗ Migration {migration_file.name} failed: {e}")
                conn.rollback()
                raise
        
        cursor.close()
        conn.close()
        
        logger.info("All migrations completed successfully!")
        
    except Exception as e:
        logger.error(f"Failed to run migrations: {e}")
        sys.exit(1)


if __name__ == "__main__":
    run_migrations()

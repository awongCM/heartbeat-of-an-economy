"""
Create Iceberg Tables
Sets up the Iceberg table structure using PyIceberg
"""

import os
import sys
from pathlib import Path
from loguru import logger
from dotenv import load_dotenv
from pyiceberg.catalog import load_catalog


def create_iceberg_tables():
    """Create Iceberg tables from DDL definitions"""
    load_dotenv()
    
    logger.info("Initializing Iceberg catalog...")
    
    try:
        # Load catalog
        catalog_uri = os.getenv("ICEBERG_CATALOG_URI", "http://localhost:8181")
        warehouse = os.getenv("ICEBERG_WAREHOUSE", "s3://warehouse/heartbeat")
        
        catalog = load_catalog(
            "rest",
            uri=catalog_uri,
            warehouse=warehouse
        )
        
        logger.info("Catalog loaded successfully")
        
        # Create namespace if it doesn't exist
        namespace = "heartbeat_economy"
        try:
            catalog.create_namespace(namespace)
            logger.info(f"Created namespace: {namespace}")
        except Exception as e:
            logger.info(f"Namespace {namespace} already exists")
        
        # Get DDL files
        ddl_dir = Path("iceberg/ddl")
        ddl_files = sorted(ddl_dir.glob("*.sql"))
        
        logger.info(f"Found {len(ddl_files)} DDL files")
        
        # Note: In practice, you would parse and execute these DDL files
        # For now, we'll log them
        for ddl_file in ddl_files:
            logger.info(f"DDL file: {ddl_file.name}")
            # TODO: Parse and execute DDL using PyIceberg API
            # This requires converting SQL DDL to PyIceberg table schema
        
        logger.warning("Note: Table creation via DDL parsing not yet implemented")
        logger.info("Please create tables manually using the DDL files in iceberg/ddl/")
        
    except Exception as e:
        logger.error(f"Failed to create Iceberg tables: {e}")
        sys.exit(1)


if __name__ == "__main__":
    create_iceberg_tables()

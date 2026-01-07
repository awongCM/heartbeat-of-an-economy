"""
Main ETL pipeline orchestrator
Coordinates extraction, transformation, and loading
"""

import os
from datetime import datetime
from typing import Optional
from loguru import logger
from dotenv import load_dotenv

from .extractors.supabase_extractor import SupabaseExtractor
from .transformers.money_flow_transformer import MoneyFlowTransformer
from .loaders.iceberg_loader import IcebergLoader
from .utils.checkpoint import CheckpointManager
from .utils.validation import DataValidator


def run_full_pipeline(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """
    Run full ETL pipeline (initial load or backfill)
    
    Args:
        start_date: Start date for data extraction (YYYY-MM-DD)
        end_date: End date for data extraction (YYYY-MM-DD)
    """
    load_dotenv()
    logger.info("Starting full ETL pipeline")
    
    # Initialize components
    extractor = SupabaseExtractor()
    transformer = MoneyFlowTransformer()
    loader = IcebergLoader()
    validator = DataValidator()
    
    # Extract
    logger.info("Extracting data from Supabase...")
    raw_data = extractor.extract_full(start_date, end_date)
    logger.info(f"Extracted {len(raw_data)} records")
    
    # Transform
    logger.info("Transforming data...")
    transformed_data = transformer.transform(raw_data)
    logger.info(f"Transformed {len(transformed_data)} records")
    
    # Validate
    logger.info("Validating data...")
    validation_result = validator.validate(transformed_data)
    if not validation_result.is_valid:
        logger.error(f"Validation failed: {validation_result.errors}")
        raise ValueError("Data validation failed")
    
    # Load
    logger.info("Loading data to Iceberg...")
    loader.load_fact_money_flow(transformed_data)
    logger.info("Full pipeline complete!")


def run_incremental_pipeline():
    """
    Run incremental ETL pipeline
    Processes only new/changed records since last run
    """
    load_dotenv()
    logger.info("Starting incremental ETL pipeline")
    
    # Initialize components
    extractor = SupabaseExtractor()
    transformer = MoneyFlowTransformer()
    loader = IcebergLoader()
    validator = DataValidator()
    checkpoint_mgr = CheckpointManager()
    
    # Get last checkpoint
    last_checkpoint = checkpoint_mgr.get_last_checkpoint("money_flow_events")
    logger.info(f"Last checkpoint: {last_checkpoint}")
    
    # Extract incrementally
    logger.info("Extracting incremental data from Supabase...")
    raw_data = extractor.extract_incremental(last_checkpoint)
    
    if raw_data.empty:
        logger.info("No new data to process")
        return
    
    logger.info(f"Extracted {len(raw_data)} new records")
    
    # Transform
    logger.info("Transforming data...")
    transformed_data = transformer.transform(raw_data)
    
    # Validate
    logger.info("Validating data...")
    validation_result = validator.validate(transformed_data)
    if not validation_result.is_valid:
        logger.error(f"Validation failed: {validation_result.errors}")
        raise ValueError("Data validation failed")
    
    # Load
    logger.info("Loading data to Iceberg...")
    loader.load_fact_money_flow(transformed_data)
    
    # Update checkpoint
    new_checkpoint = datetime.now()
    checkpoint_mgr.save_checkpoint("money_flow_events", new_checkpoint)
    logger.info(f"Saved checkpoint: {new_checkpoint}")
    logger.info("Incremental pipeline complete!")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "full":
        run_full_pipeline()
    else:
        run_incremental_pipeline()

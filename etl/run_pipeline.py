"""
Main ETL pipeline orchestrator
Coordinates extraction, transformation, and loading
Supports both pandas (incremental) and Spark (large-scale) execution modes
"""

import os
from datetime import datetime
from typing import Optional, Literal
from loguru import logger
from dotenv import load_dotenv

from .extractors.supabase_extractor import SupabaseExtractor
from .transformers.money_flow_transformer import MoneyFlowTransformer
from .loaders.iceberg_loader import IcebergLoader
from .utils.checkpoint import CheckpointManager
from .utils.validation import DataValidator

# Spark imports (lazy loaded)
SparkSupabaseExtractor = None
SparkMoneyFlowTransformer = None
SparkIcebergLoader = None
SparkSessionFactory = None

ExecutionMode = Literal["pandas", "spark"]


def _load_spark_dependencies():
    """Lazy load Spark dependencies to avoid import errors when Spark is not installed"""
    global SparkSupabaseExtractor, SparkMoneyFlowTransformer, SparkIcebergLoader, SparkSessionFactory
    
    try:
        from .extractors.spark_supabase_extractor import SparkSupabaseExtractor
        from .transformers.spark_money_flow_transformer import SparkMoneyFlowTransformer
        from .loaders.spark_iceberg_loader import SparkIcebergLoader
        from .utils.spark_session import SparkSessionFactory
        logger.info("Spark dependencies loaded successfully")
    except ImportError as e:
        logger.error(f"Failed to load Spark dependencies: {e}")
        logger.error("Install PySpark with: pip install pyspark")
        raise


def run_full_pipeline(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    execution_mode: ExecutionMode = "pandas"
):
    """
    Run full ETL pipeline (initial load or backfill)
    
    Args:
        start_date: Start date for data extraction (YYYY-MM-DD)
        end_date: End date for data extraction (YYYY-MM-DD)
        execution_mode: Use 'pandas' for small-medium data, 'spark' for large-scale
    """
    load_dotenv()
    logger.info(f"Starting full ETL pipeline with {execution_mode} execution mode")
    
    if execution_mode == "spark":
        run_full_pipeline_spark(start_date, end_date)
    else:
        run_full_pipeline_pandas(start_date, end_date)


def run_full_pipeline_pandas(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """Run full pipeline using pandas (original implementation)"""
    logger.info("Using pandas execution mode")
    
    # Initialize components
    extractor = SupabaseExtractor()
    transformer = MoneyFlowTransformer(supabase_client=extractor.client)  # Pass Supabase client for dimension enrichment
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


def run_full_pipeline_spark(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """Run full pipeline using Spark for large-scale processing"""
    _load_spark_dependencies()
    logger.info("Using Spark execution mode for large-scale processing")
    
    spark = None
    try:
        # Initialize Spark session
        spark = SparkSessionFactory.get_or_create("heartbeat_etl_full")
        
        # Initialize Spark components
        extractor = SparkSupabaseExtractor(spark)
        transformer = SparkMoneyFlowTransformer(spark)
        loader = SparkIcebergLoader(spark)
        
        # Extract
        logger.info("Extracting data from Supabase using Spark...")
        raw_data_df = extractor.extract_full(start_date, end_date)
        
        # Transform
        logger.info("Transforming data using Spark...")
        transformed_df = transformer.transform(raw_data_df)
        
        # Cache to avoid recomputation
        transformed_df.cache()
        
        # Load to Iceberg
        logger.info("Loading data to Iceberg using Spark...")
        loader.load_fact_money_flow(transformed_df, write_mode="append")
        
        # Optimize table after large load
        logger.info("Optimizing Iceberg table...")
        loader.optimize_table("fact_money_flow")
        
        logger.info("Spark full pipeline complete!")
        
    except Exception as e:
        logger.error(f"Spark pipeline failed: {e}", exc_info=True)
        raise
    finally:
        if spark:
            # Don't stop session, might be reused
            logger.info("Spark pipeline finished (session kept alive for reuse)")


def run_incremental_pipeline(execution_mode: ExecutionMode = "pandas"):
    """
    Run incremental ETL pipeline
    Processes only new/changed records since last run
    
    Args:
        execution_mode: Use 'pandas' for incremental, 'spark' for large backlog
    """
    load_dotenv()
    logger.info(f"Starting incremental ETL pipeline with {execution_mode} mode")
    
    if execution_mode == "spark":
        run_incremental_pipeline_spark()
    else:
        run_incremental_pipeline_pandas()


def run_incremental_pipeline_pandas():
    """Run incremental pipeline using pandas (original implementation)"""
    logger.info("Using pandas execution mode")
    
    # Initialize components
    extractor = SupabaseExtractor()
    transformer = MoneyFlowTransformer(supabase_client=extractor.client)  # Pass Supabase client for dimension enrichment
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


def run_incremental_pipeline_spark():
    """Run incremental pipeline using Spark (for large backlogs)"""
    _load_spark_dependencies()
    logger.info("Using Spark execution mode for incremental processing")
    
    spark = None
    try:
        # Initialize Spark session
        spark = SparkSessionFactory.get_or_create("heartbeat_etl_incremental")
        
        # Initialize components
        extractor = SparkSupabaseExtractor(spark)
        transformer = SparkMoneyFlowTransformer(spark)
        loader = SparkIcebergLoader(spark)
        checkpoint_mgr = CheckpointManager()
        
        # Get last checkpoint
        last_checkpoint = checkpoint_mgr.get_last_checkpoint("money_flow_events")
        logger.info(f"Last checkpoint: {last_checkpoint}")
        
        # Extract incrementally
        logger.info("Extracting incremental data using Spark...")
        raw_data_df = extractor.extract_incremental(last_checkpoint)
        
        if raw_data_df.rdd.isEmpty():
            logger.info("No new data to process")
            return
        
        # Transform
        logger.info("Transforming data using Spark...")
        transformed_df = transformer.transform(raw_data_df)
        
        # Load to Iceberg
        logger.info("Loading data to Iceberg using Spark...")
        loader.load_fact_money_flow(transformed_df, write_mode="append")
        
        # Update checkpoint
        new_checkpoint = datetime.now()
        checkpoint_mgr.save_checkpoint("money_flow_events", new_checkpoint)
        logger.info(f"Saved checkpoint: {new_checkpoint}")
        logger.info("Spark incremental pipeline complete!")
        
    except Exception as e:
        logger.error(f"Spark incremental pipeline failed: {e}", exc_info=True)
        raise
    finally:
        if spark:
            logger.info("Spark pipeline finished (session kept alive for reuse)")


def run_historical_reprocessing(
    start_date: str,
    end_date: str,
    batch_size_days: int = 30
):
    """
    Run historical data reprocessing in batches using Spark
    Optimized for large-scale backfills
    
    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        batch_size_days: Process in batches of N days
    """
    _load_spark_dependencies()
    load_dotenv()
    
    logger.info(f"Starting historical reprocessing from {start_date} to {end_date}")
    logger.info(f"Batch size: {batch_size_days} days")
    
    from datetime import datetime, timedelta
    
    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date, "%Y-%m-%d")
    
    spark = None
    try:
        spark = SparkSessionFactory.get_or_create("heartbeat_etl_reprocessing")
        extractor = SparkSupabaseExtractor(spark)
        transformer = SparkMoneyFlowTransformer(spark)
        loader = SparkIcebergLoader(spark)
        
        current_dt = start_dt
        batch_num = 1
        
        while current_dt < end_dt:
            batch_end_dt = min(current_dt + timedelta(days=batch_size_days), end_dt)
            
            logger.info(f"Processing batch {batch_num}: {current_dt.date()} to {batch_end_dt.date()}")
            
            # Extract batch
            raw_data_df = extractor.extract_by_date_range(
                str(current_dt.date()),
                str(batch_end_dt.date())
            )
            
            if not raw_data_df.rdd.isEmpty():
                # Transform and load
                transformed_df = transformer.transform(raw_data_df)
                loader.load_fact_money_flow(transformed_df, write_mode="append")
                
                record_count = transformed_df.count()
                logger.info(f"Batch {batch_num} complete: {record_count} records processed")
            else:
                logger.info(f"Batch {batch_num}: No data found")
            
            current_dt = batch_end_dt
            batch_num += 1
        
        # Final optimization
        logger.info("Running final table optimization...")
        loader.optimize_table("fact_money_flow")
        loader.expire_snapshots("fact_money_flow", older_than_days=7)
        
        logger.info("Historical reprocessing complete!")
        
    except Exception as e:
        logger.error(f"Historical reprocessing failed: {e}", exc_info=True)
        raise
    finally:
        if spark:
            SparkSessionFactory.stop()
            logger.info("Spark session stopped")


if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description="Run ETL pipeline")
    parser.add_argument(
        "mode",
        choices=["incremental", "full", "reprocess"],
        default="incremental",
        nargs="?",
        help="Pipeline mode: incremental (default), full, or reprocess"
    )
    parser.add_argument(
        "--execution-mode",
        choices=["pandas", "spark"],
        default="pandas",
        help="Execution engine: pandas (default) or spark"
    )
    parser.add_argument(
        "--start-date",
        help="Start date for full/reprocess mode (YYYY-MM-DD)"
    )
    parser.add_argument(
        "--end-date",
        help="End date for full/reprocess mode (YYYY-MM-DD)"
    )
    parser.add_argument(
        "--batch-size-days",
        type=int,
        default=30,
        help="Batch size in days for reprocess mode (default: 30)"
    )
    
    args = parser.parse_args()
    
    if args.mode == "full":
        run_full_pipeline(args.start_date, args.end_date, args.execution_mode)
    elif args.mode == "reprocess":
        if not args.start_date or not args.end_date:
            parser.error("--start-date and --end-date required for reprocess mode")
        run_historical_reprocessing(args.start_date, args.end_date, args.batch_size_days)
    else:
        run_incremental_pipeline(args.execution_mode)

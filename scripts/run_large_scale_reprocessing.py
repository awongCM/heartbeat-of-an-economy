#!/usr/bin/env python3
"""
Script to run large-scale historical data reprocessing using Spark
Handles multi-year backfills efficiently
"""

import argparse
from datetime import datetime
from loguru import logger
from dotenv import load_dotenv

from etl.run_pipeline import run_historical_reprocessing


def main():
    """Main entry point for historical reprocessing"""
    parser = argparse.ArgumentParser(
        description="Run large-scale historical data reprocessing with Spark"
    )
    
    parser.add_argument(
        "--start-date",
        required=True,
        help="Start date for reprocessing (YYYY-MM-DD)"
    )
    
    parser.add_argument(
        "--end-date",
        required=True,
        help="End date for reprocessing (YYYY-MM-DD)"
    )
    
    parser.add_argument(
        "--batch-size-days",
        type=int,
        default=30,
        help="Process data in batches of N days (default: 30)"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate configuration without running pipeline"
    )
    
    args = parser.parse_args()
    
    # Load environment variables
    load_dotenv()
    
    # Validate dates
    try:
        start_dt = datetime.strptime(args.start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(args.end_date, "%Y-%m-%d")
        
        if start_dt >= end_dt:
            logger.error("Start date must be before end date")
            return 1
        
        days_diff = (end_dt - start_dt).days
        num_batches = (days_diff // args.batch_size_days) + 1
        
        logger.info(f"Reprocessing configuration:")
        logger.info(f"  Date range: {args.start_date} to {args.end_date}")
        logger.info(f"  Total days: {days_diff}")
        logger.info(f"  Batch size: {args.batch_size_days} days")
        logger.info(f"  Estimated batches: {num_batches}")
        
        if args.dry_run:
            logger.info("Dry run mode - exiting without processing")
            return 0
        
        # Run the reprocessing
        logger.info("Starting historical reprocessing with Spark...")
        run_historical_reprocessing(
            args.start_date,
            args.end_date,
            args.batch_size_days
        )
        
        logger.info("Reprocessing complete!")
        return 0
        
    except ValueError as e:
        logger.error(f"Invalid date format: {e}")
        return 1
    except Exception as e:
        logger.error(f"Reprocessing failed: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    exit(main())

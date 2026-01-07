"""
Generate incremental transaction data for existing entities.
This simulates new data arriving in the transactional system.

Usage:
    python scripts/generate_incremental_data.py --start-date 2023-01-08 --end-date 2023-01-14
"""
import argparse
from datetime import datetime, timedelta
from loguru import logger
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

from data_generation.generators.household import HouseholdGenerator
from data_generation.generators.business import BusinessGenerator
from data_generation.generators.government import GovernmentGenerator
from data_generation.generators.foreign_trade import ForeignTradeGenerator
from data_generation.generators.transaction_mapper import TransactionMapper
from data_generation.generators.scenarios import ScenarioManager
from data_generation.db_writer import DatabaseWriter


def generate_incremental_transactions(start_date: str, end_date: str, apply_scenarios: bool = True):
    """
    Generate transactions for a date range using existing households and businesses.
    
    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        apply_scenarios: Whether to apply economic scenario multipliers
    """
    logger.info(f"Generating incremental transactions from {start_date} to {end_date}")
    
    # Initialize database writer
    db_writer = DatabaseWriter(use_supabase=True)
    
    # Fetch existing entities from database
    logger.info("Fetching existing households and businesses from database...")
    households_response = db_writer.client.table("households").select(
        "household_id, household_code"
    ).execute()
    businesses_response = db_writer.client.table("businesses").select(
        "business_id, business_code, is_exporter, is_importer"
    ).execute()
    
    households = households_response.data
    businesses = businesses_response.data
    
    if not households or not businesses:
        logger.error("No households or businesses found in database!")
        logger.error("Run 'python -m data_generation.generate_seed_data' first to create entities.")
        return
    
    logger.info(f"Found {len(households)} households and {len(businesses)} businesses")
    
    # Initialize generators
    household_gen = HouseholdGenerator(len(households))
    business_gen = BusinessGenerator(len(businesses))
    government_gen = GovernmentGenerator()
    foreign_gen = ForeignTradeGenerator()
    scenario_mgr = ScenarioManager() if apply_scenarios else None
    
    # Initialize mapper
    mapper = TransactionMapper(households=households, businesses=businesses)
    
    # Parse dates
    current_date = datetime.strptime(start_date, "%Y-%m-%d").date()
    end_date_obj = datetime.strptime(end_date, "%Y-%m-%d").date()
    
    total_transactions = 0
    
    # Generate transactions day by day
    while current_date <= end_date_obj:
        logger.info(f"Generating transactions for {current_date}")
        
        active_scenario = scenario_mgr.get_active_scenario(current_date) if scenario_mgr else None
        daily_transactions = []
        
        # Generate daily transactions from all sources
        daily_transactions.extend(
            household_gen.generate_daily_transactions(current_date, businesses, active_scenario)
        )
        daily_transactions.extend(
            business_gen.generate_daily_transactions(current_date, households, active_scenario)
        )
        daily_transactions.extend(
            government_gen.generate_daily_transactions(current_date, households, businesses, active_scenario)
        )
        daily_transactions.extend(
            foreign_gen.generate_daily_transactions(current_date, businesses, active_scenario)
        )
        
        # Map to database schema and insert
        if daily_transactions:
            mapped_transactions = mapper.map_batch(daily_transactions)
            db_writer.insert_money_flow_events(mapped_transactions)
            total_transactions += len(mapped_transactions)
            logger.info(f"  → Inserted {len(mapped_transactions)} transactions")
        
        current_date += timedelta(days=1)
    
    logger.info(f"✓ Generated {total_transactions} new transactions!")
    logger.info(f"Date range: {start_date} to {end_date}")
    
    return total_transactions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate incremental transaction data for existing entities"
    )
    parser.add_argument(
        "--start-date",
        required=True,
        help="Start date in YYYY-MM-DD format (e.g., 2023-01-08)"
    )
    parser.add_argument(
        "--end-date",
        required=True,
        help="End date in YYYY-MM-DD format (e.g., 2023-01-14)"
    )
    parser.add_argument(
        "--no-scenarios",
        action="store_true",
        help="Disable economic scenario multipliers"
    )
    
    args = parser.parse_args()
    
    try:
        count = generate_incremental_transactions(
            start_date=args.start_date,
            end_date=args.end_date,
            apply_scenarios=not args.no_scenarios
        )
        print(f"\n✓ Success! Generated {count:,} new transactions.")
        print(f"\nNext steps:")
        print(f"  1. Run ETL to process new data:")
        print(f"     python -m etl.run_pipeline")
        print(f"  2. Query via Trino:")
        print(f'     docker exec heartbeat-trino trino --execute "SELECT COUNT(*) FROM iceberg.heartbeat_economy.fact_money_flow"')
        
    except Exception as e:
        logger.error(f"Failed to generate data: {e}")
        raise

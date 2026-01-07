"""
Main data generation script
Orchestrates the generation of synthetic economic data
"""

import os
from datetime import datetime, timedelta
from typing import Optional
import yaml
from loguru import logger
from dotenv import load_dotenv

from .generators.household import HouseholdGenerator
from .generators.business import BusinessGenerator
from .generators.government import GovernmentGenerator
from .generators.foreign_trade import ForeignTradeGenerator
from .generators.scenarios import ScenarioManager
from .generators.transaction_mapper import TransactionMapper
from .db_writer import DatabaseWriter


def load_config(config_path: str = "data_generation/config/generation_params.yml") -> dict:
    """Load generation parameters from config file"""
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def generate_all_data(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    num_households: int = 10000,
    num_businesses: int = 1000,
    apply_scenarios: bool = True
):
    """
    Generate complete synthetic economic data
    
    Args:
        start_date: Start date for data generation (YYYY-MM-DD)
        end_date: End date for data generation (YYYY-MM-DD)
        num_households: Number of households to generate
        num_businesses: Number of businesses to generate
        apply_scenarios: Whether to apply economic scenarios
    """
    load_dotenv()
    
    # Set defaults
    start_date = start_date or os.getenv("SEED_START_DATE", "2023-01-01")
    end_date = end_date or os.getenv("SEED_END_DATE", "2024-12-31")
    
    logger.info(f"Starting data generation from {start_date} to {end_date}")
    logger.info(f"Generating {num_households} households and {num_businesses} businesses")
    
    # Initialize database writer
    use_supabase = os.getenv("USE_SUPABASE", "true").lower() == "true"
    db_writer = DatabaseWriter(use_supabase=use_supabase)
    
    # Initialize generators
    household_gen = HouseholdGenerator(num_households)
    business_gen = BusinessGenerator(num_businesses)
    government_gen = GovernmentGenerator()
    foreign_gen = ForeignTradeGenerator()
    
    if apply_scenarios:
        scenario_mgr = ScenarioManager()
        logger.info("Scenarios will be applied during generation")
    
    # Generate entities
    logger.info("Generating economic entities...")
    households = household_gen.generate_households()
    businesses = business_gen.generate_businesses()
    
    # Save entities to database
    logger.info("Saving entities to database...")
    db_writer.insert_households(households)
    db_writer.insert_businesses(businesses)
    
    
    logger.info(f"Generated {len(households)} households")
    logger.info(f"Generated {len(businesses)} businesses")
    
    # Initialize transaction mapper with entity lookups
    mapper = TransactionMapper(households=households, businesses=businesses)
    
    # Generate transactions day by day
    logger.info("Generating transactions...")
    current_date = datetime.strptime(start_date, "%Y-%m-%d").date()
    end_date_obj = datetime.strptime(end_date, "%Y-%m-%d").date()
    
    total_transactions = 0
    
    while current_date <= end_date_obj:
        logger.info(f"Generating transactions for {current_date}")
        
        # Get active scenario for this date
        active_scenario = None
        if apply_scenarios:
            active_scenario = scenario_mgr.get_active_scenario(current_date)
        
        # Generate daily transactions
        daily_transactions = []
        
        # Household transactions (wages, consumption)
        daily_transactions.extend(
            household_gen.generate_daily_transactions(
                current_date, businesses, active_scenario
            )
        )
        
        # Business transactions (wages, taxes, investments)
        daily_transactions.extend(
            business_gen.generate_daily_transactions(
                current_date, households, active_scenario
            )
        )
        
        # Government transactions (spending, transfers)
        daily_transactions.extend(
            government_gen.generate_daily_transactions(
                current_date, households, businesses, active_scenario
            )
        )
        
        # Foreign trade
        daily_transactions.extend(
            foreign_gen.generate_daily_transactions(
                current_date, businesses, active_scenario
            )
        )
        
        # Map transactions to database schema
        if daily_transactions:
            mapped_transactions = mapper.map_batch(daily_transactions)
            db_writer.insert_money_flow_events(mapped_transactions)
            total_transactions += len(mapped_transactions)
        
        current_date += timedelta(days=1)
    
    logger.info(f"Generated {total_transactions} total transactions")
    logger.info("Data generation complete!")


if __name__ == "__main__":
    generate_all_data()

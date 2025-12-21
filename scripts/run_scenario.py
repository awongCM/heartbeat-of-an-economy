"""
Run Economic Scenario
Applies an economic scenario to the data generation
"""

import sys
from datetime import datetime, date
from loguru import logger
from dotenv import load_dotenv

from data_generation.generators.scenarios import ScenarioManager


def run_scenario(scenario_code: str, start_date: str, end_date: str):
    """
    Run a specific economic scenario
    
    Args:
        scenario_code: Code of the scenario to run
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
    """
    load_dotenv()
    
    logger.info(f"Running scenario: {scenario_code}")
    logger.info(f"Date range: {start_date} to {end_date}")
    
    # Initialize scenario manager
    scenario_mgr = ScenarioManager()
    
    # Get scenario
    start = datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.strptime(end_date, "%Y-%m-%d").date()
    
    scenario = scenario_mgr.get_active_scenario(start)
    
    if scenario is None:
        logger.error(f"No scenario found for code: {scenario_code}")
        sys.exit(1)
    
    logger.info(f"Found scenario: {scenario.name}")
    logger.info(f"Type: {scenario.scenario_type}")
    logger.info(f"Impact multiplier: {scenario.impact_multiplier}")
    logger.info(f"Affected sectors: {scenario.affected_sectors}")
    
    # TODO: Trigger data generation with this scenario
    logger.info("Scenario configuration loaded. Ready for data generation.")
    

def list_scenarios():
    """List all available scenarios"""
    scenario_mgr = ScenarioManager()
    
    logger.info("Available scenarios:")
    for scenario in scenario_mgr.scenarios:
        logger.info(f"\n{scenario.code}: {scenario.name}")
        logger.info(f"  Type: {scenario.scenario_type}")
        logger.info(f"  Dates: {scenario.start_date} to {scenario.end_date}")
        logger.info(f"  Impact: {scenario.impact_multiplier}x")
        logger.info(f"  Description: {scenario.description}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python -m scripts.run_scenario list")
        print("  python -m scripts.run_scenario <scenario_code> <start_date> <end_date>")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "list":
        list_scenarios()
    elif len(sys.argv) == 4:
        run_scenario(sys.argv[1], sys.argv[2], sys.argv[3])
    else:
        print("Invalid arguments")
        sys.exit(1)

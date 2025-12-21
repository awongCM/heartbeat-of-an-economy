"""
Household data generator
Generates households and their economic activities (wages, consumption)
"""

import uuid
from typing import List, Dict, Optional
from datetime import date
import random
from faker import Faker

fake = Faker()


class HouseholdGenerator:
    """Generates household entities and their transactions"""
    
    def __init__(self, num_households: int = 10000):
        self.num_households = num_households
        self.income_brackets = ["low", "middle", "high"]
        self.income_ranges = {
            "low": (20000, 40000),
            "middle": (40000, 80000),
            "high": (80000, 200000)
        }
        
    def generate_households(self) -> List[Dict]:
        """Generate household entities"""
        households = []
        
        for i in range(self.num_households):
            income_bracket = random.choices(
                self.income_brackets,
                weights=[0.4, 0.5, 0.1],  # Distribution
                k=1
            )[0]
            
            household = {
                "household_id": str(uuid.uuid4()),
                "household_code": f"HH_{i+1:06d}",
                "income_bracket": income_bracket,
                "num_members": random.randint(1, 5),
                "location": fake.city(),
                "annual_income": random.randint(
                    *self.income_ranges[income_bracket]
                )
            }
            households.append(household)
            
        return households
    
    def generate_daily_transactions(
        self,
        transaction_date: date,
        businesses: List[Dict],
        scenario: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Generate daily household transactions
        - Receiving wages
        - Consumption spending
        """
        transactions = []
        
        # Wages (monthly, so only on certain days)
        if transaction_date.day in [1, 15]:  # Bi-monthly payroll
            # Select subset of households receiving wages
            wage_transactions = self._generate_wage_receipts(
                transaction_date, businesses, scenario
            )
            transactions.extend(wage_transactions)
        
        # Daily consumption
        consumption_transactions = self._generate_consumption(
            transaction_date, businesses, scenario
        )
        transactions.extend(consumption_transactions)
        
        return transactions
    
    def _generate_wage_receipts(
        self,
        transaction_date: date,
        businesses: List[Dict],
        scenario: Optional[Dict]
    ) -> List[Dict]:
        """Generate wage receipt transactions"""
        transactions = []
        
        # Sample households receiving wages
        # In reality, we'd track employment relationships
        # For simulation, randomly select households
        
        # TODO: Implement wage generation logic
        # This would create money_flow_events with:
        # - source: business
        # - target: household
        # - flow_type: wage
        # - amount: based on income bracket
        
        return transactions
    
    def _generate_consumption(
        self,
        transaction_date: date,
        businesses: List[Dict],
        scenario: Optional[Dict]
    ) -> List[Dict]:
        """Generate consumption spending transactions"""
        transactions = []
        
        # Each household has probability of making purchases
        # Amount varies by income bracket
        # Scenario can modify spending patterns
        
        # TODO: Implement consumption generation logic
        # This would create money_flow_events with:
        # - source: household
        # - target: business
        # - flow_type: consumption
        # - amount: based on income and scenario multiplier
        
        return transactions

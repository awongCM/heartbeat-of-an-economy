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
        
        # Each household has a probability of receiving wages
        # Approximately 60% of households are employed
        num_wage_earners = int(self.num_households * 0.6)
        
        for i in range(num_wage_earners):
            household = {
                "household_code": f"HH_{i+1:06d}",
                "income_bracket": self.income_brackets[i % len(self.income_brackets)]
            }
            
            # Random business as employer
            employer = random.choice(businesses) if businesses else None
            if not employer:
                continue
            
            # Wage amount based on income bracket
            base_wage = random.randint(
                *self.income_ranges[household["income_bracket"]]
            ) / 26  # Bi-weekly
            
            # Apply scenario multiplier if present
            wage_amount = base_wage
            if scenario:
                wage_amount *= scenario.impact_multiplier
            
            transaction = {
                "source_sector_code": employer["business_code"],
                "target_sector_code": household["household_code"].split("_")[0],
                "amount": round(wage_amount, 2),
                "currency": "LOCAL",
                "flow_type": "wage",
                "settlement_date": transaction_date.isoformat(),
                "event_timestamp": f"{transaction_date}T09:00:00Z",
                "is_domestic": True,
                "description": f"Wage payment from {employer['business_code']}"
            }
            transactions.append(transaction)
        
        return transactions
    
    def _generate_consumption(
        self,
        transaction_date: date,
        businesses: List[Dict],
        scenario: Optional[Dict]
    ) -> List[Dict]:
        """Generate consumption spending transactions"""
        transactions = []
        
        # Each household has a daily probability of spending
        spending_probability = 0.4  # 40% chance of spending on any given day
        
        for i in range(self.num_households):
            if random.random() > spending_probability:
                continue
            
            household = {
                "household_code": f"HH_{i+1:06d}",
                "income_bracket": self.income_brackets[i % len(self.income_brackets)]
            }
            
            # Random business as seller
            seller = random.choice(businesses) if businesses else None
            if not seller:
                continue
            
            # Spending amount based on income bracket (daily)
            daily_spend = random.uniform(
                self.income_ranges[household["income_bracket"]][0] / 365,
                self.income_ranges[household["income_bracket"]][1] / 365
            )
            
            # Apply scenario multiplier if present
            spend_amount = daily_spend
            if scenario:
                spend_amount *= scenario.impact_multiplier
            
            transaction = {
                "source_sector_code": household["household_code"].split("_")[0],
                "target_sector_code": seller["business_code"],
                "amount": round(spend_amount, 2),
                "currency": "LOCAL",
                "flow_type": "consumption",
                "settlement_date": transaction_date.isoformat(),
                "event_timestamp": f"{transaction_date}T{random.randint(9, 18):02d}:{random.randint(0, 59):02d}:00Z",
                "is_domestic": True,
                "description": f"Consumption spending at {seller['business_code']}"
            }
            transactions.append(transaction)
        
        return transactions

"""
Government data generator
Generates government economic activities
"""

from typing import List, Dict, Optional
from datetime import date
import random


class GovernmentGenerator:
    """Generates government transactions"""
    
    def __init__(self):
        self.spending_types = [
            "infrastructure", "education", "healthcare",
            "defense", "public_services", "subsidies"
        ]
        
    def generate_daily_transactions(
        self,
        transaction_date: date,
        households: List[Dict],
        businesses: List[Dict],
        scenario: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Generate daily government transactions
        - Tax collection (handled in household/business generators)
        - Government spending
        - Social transfers
        """
        transactions = []
        
        # Government spending (varies by day of month)
        spending = self._generate_government_spending(
            transaction_date, businesses, scenario
        )
        transactions.extend(spending)
        
        # Social transfers (monthly on specific days)
        if transaction_date.day in [5, 15, 25]:
            transfers = self._generate_social_transfers(
                transaction_date, households, scenario
            )
            transactions.extend(transfers)
        
        return transactions
    
    def _generate_government_spending(
        self,
        transaction_date: date,
        businesses: List[Dict],
        scenario: Optional[Dict]
    ) -> List[Dict]:
        """Generate government spending transactions"""
        transactions = []
        
        # Government spends on 60% of businesses on average
        num_spending_targets = int(len(businesses) * 0.6) if businesses else 0
        
        for _ in range(num_spending_targets):
            if not businesses:
                break
            
            business = random.choice(businesses)
            spending_type = random.choice(self.spending_types)
            
            # Spending amount varies by type
            spending_amounts = {
                "infrastructure": (5000, 50000),
                "education": (1000, 10000),
                "healthcare": (2000, 20000),
                "defense": (10000, 100000),
                "public_services": (1000, 15000),
                "subsidies": (500, 5000)
            }
            
            spending_amount = random.uniform(*spending_amounts[spending_type])
            
            if scenario:
                spending_amount *= scenario.impact_multiplier
            
            transaction = {
                "source_sector_code": "GOV_SPENDING",
                "target_sector_code": business["business_code"],
                "amount": round(spending_amount, 2),
                "currency": "LOCAL",
                "flow_type": "government_spending",
                "settlement_date": transaction_date.isoformat(),
                "event_timestamp": f"{transaction_date}T11:00:00Z",
                "is_domestic": True,
                "description": f"Government {spending_type} spending to {business['business_code']}"
            }
            transactions.append(transaction)
        
        return transactions
    
    def _generate_social_transfers(
        self,
        transaction_date: date,
        households: List[Dict],
        scenario: Optional[Dict]
    ) -> List[Dict]:
        """Generate social transfer transactions"""
        transactions = []
        
        # Social transfers go to 30% of households (lower income brackets)
        num_transfer_recipients = int(len(households) * 0.3) if households else 0
        
        for i in range(num_transfer_recipients):
            household_code = f"HH_{i+1:06d}"
            
            # Transfer amount (flat amount for most, could be income-tested)
            transfer_amount = random.uniform(200, 800)
            
            if scenario:
                transfer_amount *= scenario.impact_multiplier
            
            transaction = {
                "source_sector_code": "GOV_TRANSFER",
                "target_sector_code": household_code,
                "amount": round(transfer_amount, 2),
                "currency": "LOCAL",
                "flow_type": "social_transfer",
                "settlement_date": transaction_date.isoformat(),
                "event_timestamp": f"{transaction_date}T08:00:00Z",
                "is_domestic": True,
                "description": f"Social transfer to {household_code}"
            }
            transactions.append(transaction)
        
        return transactions

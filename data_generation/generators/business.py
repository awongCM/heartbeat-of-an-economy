"""
Business data generator
Generates businesses and their economic activities
"""

import uuid
from typing import List, Dict, Optional
from datetime import date
import random
from faker import Faker

fake = Faker()


class BusinessGenerator:
    """Generates business entities and their transactions"""
    
    def __init__(self, num_businesses: int = 1000):
        self.num_businesses = num_businesses
        self.industries = [
            "retail", "manufacturing", "services", 
            "technology", "finance", "healthcare"
        ]
        self.size_categories = ["small", "medium", "large"]
        
    def generate_businesses(self) -> List[Dict]:
        """Generate business entities"""
        businesses = []
        
        for i in range(self.num_businesses):
            size = random.choices(
                self.size_categories,
                weights=[0.7, 0.2, 0.1],
                k=1
            )[0]
            
            business = {
                "business_id": str(uuid.uuid4()),
                "business_code": f"BIZ_{i+1:06d}",
                "business_name": fake.company(),
                "industry": random.choice(self.industries),
                "size_category": size,
                "is_exporter": random.random() < 0.2,  # 20% exporters
                "is_importer": random.random() < 0.3,  # 30% importers
            }
            businesses.append(business)
            
        return businesses
    
    def generate_daily_transactions(
        self,
        transaction_date: date,
        households: List[Dict],
        scenario: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Generate daily business transactions
        - Paying wages
        - Paying taxes
        - Investments
        - Inter-business transactions
        """
        transactions = []
        
        # Wages payment (bi-monthly)
        if transaction_date.day in [1, 15]:
            wage_payments = self._generate_wage_payments(
                transaction_date, households, scenario
            )
            transactions.extend(wage_payments)
        
        # Tax payments (monthly)
        if transaction_date.day == 1:
            tax_payments = self._generate_tax_payments(
                transaction_date, scenario
            )
            transactions.extend(tax_payments)
        
        # Daily business-to-business transactions
        b2b_transactions = self._generate_b2b_transactions(
            transaction_date, scenario
        )
        transactions.extend(b2b_transactions)
        
        return transactions
    
    def _generate_wage_payments(
        self,
        transaction_date: date,
        households: List[Dict],
        scenario: Optional[Dict]
    ) -> List[Dict]:
        """Generate wage payment transactions"""
        transactions = []
        
        # TODO: Implement wage payment logic
        # Creates money_flow_events with:
        # - source: business
        # - target: household
        # - flow_type: wage
        
        return transactions
    
    def _generate_tax_payments(
        self,
        transaction_date: date,
        scenario: Optional[Dict]
    ) -> List[Dict]:
        """Generate tax payment transactions"""
        transactions = []
        
        # TODO: Implement tax payment logic
        # Creates money_flow_events with:
        # - source: business
        # - target: government
        # - flow_type: tax
        
        return transactions
    
    def _generate_b2b_transactions(
        self,
        transaction_date: date,
        scenario: Optional[Dict]
    ) -> List[Dict]:
        """Generate business-to-business transactions"""
        transactions = []
        
        # TODO: Implement B2B transaction logic
        # Creates money_flow_events with:
        # - source: business
        # - target: business
        # - flow_type: b2b_payment
        
        return transactions

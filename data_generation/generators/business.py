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
        
        # Each business pays approximately 5-20 employees depending on size
        employees_per_business = {
            "small": random.randint(3, 10),
            "medium": random.randint(20, 50),
            "large": random.randint(100, 500)
        }
        
        for i in range(self.num_businesses):
            business_code = f"BIZ_{i+1:06d}"
            size_idx = i % 3  # Distribute sizes
            size = self.size_categories[size_idx]
            num_employees = employees_per_business[size]
            
            # Pay wages to random employees
            for _ in range(num_employees):
                household_idx = random.randint(0, len(households) - 1) if households else 0
                household_code = f"HH_{household_idx + 1:06d}"
                
                # Wage based on business size
                base_wages = {
                    "small": (1000, 3000),
                    "medium": (2000, 5000),
                    "large": (3000, 8000)
                }
                wage_amount = random.uniform(*base_wages[size])
                
                if scenario:
                    wage_amount *= scenario.impact_multiplier
                
                transaction = {
                    "source_sector_code": business_code,
                    "target_sector_code": household_code,
                    "amount": round(wage_amount, 2),
                    "currency": "LOCAL",
                    "flow_type": "wage",
                    "settlement_date": transaction_date.isoformat(),
                    "event_timestamp": f"{transaction_date}T09:00:00Z",
                    "is_domestic": True,
                    "description": f"Wage payment from {business_code}"
                }
                transactions.append(transaction)
        
        return transactions
    
    def _generate_tax_payments(
        self,
        transaction_date: date,
        scenario: Optional[Dict]
    ) -> List[Dict]:
        """Generate tax payment transactions"""
        transactions = []
        
        # 30% of businesses pay taxes on any given monthly cycle
        for i in range(self.num_businesses):
            if random.random() > 0.3:
                continue
            
            business_code = f"BIZ_{i+1:06d}"
            size_idx = i % 3
            size = self.size_categories[size_idx]
            
            # Tax amount based on business size (rough estimate)
            tax_bases = {
                "small": (500, 2000),
                "medium": (2000, 8000),
                "large": (8000, 30000)
            }
            tax_amount = random.uniform(*tax_bases[size])
            
            if scenario:
                tax_amount *= scenario.impact_multiplier
            
            transaction = {
                "source_sector_code": business_code,
                "target_sector_code": "GOV_REVENUE",
                "amount": round(tax_amount, 2),
                "currency": "LOCAL",
                "flow_type": "tax_payment",
                "settlement_date": transaction_date.isoformat(),
                "event_timestamp": f"{transaction_date}T10:00:00Z",
                "is_domestic": True,
                "description": f"Tax payment from {business_code}"
            }
            transactions.append(transaction)
        
        return transactions
    
    def _generate_b2b_transactions(
        self,
        transaction_date: date,
        scenario: Optional[Dict]
    ) -> List[Dict]:
        """Generate business-to-business transactions"""
        transactions = []
        
        # 40% of businesses engage in B2B transactions daily
        for i in range(self.num_businesses):
            if random.random() > 0.4:
                continue
            
            buyer_code = f"BIZ_{i+1:06d}"
            seller_idx = random.randint(0, self.num_businesses - 1)
            seller_code = f"BIZ_{seller_idx + 1:06d}"
            
            # Avoid self-transactions
            if buyer_code == seller_code:
                continue
            
            # B2B transaction amount
            b2b_amount = random.uniform(1000, 50000)
            
            if scenario:
                b2b_amount *= scenario.impact_multiplier
            
            transaction = {
                "source_sector_code": seller_code,
                "target_sector_code": buyer_code,
                "amount": round(b2b_amount, 2),
                "currency": "LOCAL",
                "flow_type": "b2b_payment",
                "settlement_date": transaction_date.isoformat(),
                "event_timestamp": f"{transaction_date}T{random.randint(9, 17):02d}:{random.randint(0, 59):02d}:00Z",
                "is_domestic": True,
                "description": f"B2B transaction from {seller_code} to {buyer_code}"
            }
            transactions.append(transaction)
        
        return transactions

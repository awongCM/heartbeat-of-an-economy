"""
Foreign trade data generator
Generates cross-border economic activities
"""

from typing import List, Dict, Optional
from datetime import date
import random


class ForeignTradeGenerator:
    """Generates foreign trade and capital flow transactions"""
    
    def __init__(self):
        self.trade_types = ["export", "import", "remittance", "investment"]
        
    def generate_daily_transactions(
        self,
        transaction_date: date,
        businesses: List[Dict],
        scenario: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Generate daily foreign transactions
        - Exports
        - Imports
        - Remittances
        - Foreign investment
        """
        transactions = []
        
        # Exports
        exports = self._generate_exports(
            transaction_date, businesses, scenario
        )
        transactions.extend(exports)
        
        # Imports
        imports = self._generate_imports(
            transaction_date, businesses, scenario
        )
        transactions.extend(imports)
        
        # Remittances (less frequent)
        if random.random() < 0.3:
            remittances = self._generate_remittances(
                transaction_date, scenario
            )
            transactions.extend(remittances)
        
        return transactions
    
    def _generate_exports(
        self,
        transaction_date: date,
        businesses: List[Dict],
        scenario: Optional[Dict]
    ) -> List[Dict]:
        """Generate export transactions"""
        transactions = []
        
        # 20% of businesses are exporters; 10% chance of export activity any day
        if not businesses:
            return transactions
        
        num_exporters = int(len(businesses) * 0.2)
        
        for i in range(num_exporters):
            if random.random() > 0.1:  # 10% daily activity
                continue
            
            exporter = businesses[i] if i < len(businesses) else businesses[0]
            
            # Export amount
            export_amount = random.uniform(5000, 100000)
            
            if scenario:
                export_amount *= scenario.impact_multiplier
            
            transaction = {
                "source_sector_code": "FOR_TRADE",
                "target_sector_code": exporter["business_code"],
                "amount": round(export_amount, 2),
                "currency": "USD",  # Foreign currency
                "flow_type": "export_revenue",
                "settlement_date": transaction_date.isoformat(),
                "event_timestamp": f"{transaction_date}T12:00:00Z",
                "is_domestic": False,
                "description": f"Export revenue to {exporter['business_code']}"
            }
            transactions.append(transaction)
        
        return transactions
    
    def _generate_imports(
        self,
        transaction_date: date,
        businesses: List[Dict],
        scenario: Optional[Dict]
    ) -> List[Dict]:
        """Generate import transactions"""
        transactions = []
        
        # 30% of businesses are importers; 8% chance of import activity any day
        if not businesses:
            return transactions
        
        num_importers = int(len(businesses) * 0.3)
        
        for i in range(num_importers):
            if random.random() > 0.08:  # 8% daily activity
                continue
            
            importer = businesses[i] if i < len(businesses) else businesses[0]
            
            # Import amount
            import_amount = random.uniform(3000, 80000)
            
            if scenario:
                import_amount *= scenario.impact_multiplier
            
            transaction = {
                "source_sector_code": importer["business_code"],
                "target_sector_code": "FOR_TRADE",
                "amount": round(import_amount, 2),
                "currency": "USD",  # Foreign currency
                "flow_type": "import_cost",
                "settlement_date": transaction_date.isoformat(),
                "event_timestamp": f"{transaction_date}T13:00:00Z",
                "is_domestic": False,
                "description": f"Import cost from {importer['business_code']}"
            }
            transactions.append(transaction)
        
        return transactions
    
    def _generate_remittances(
        self,
        transaction_date: date,
        scenario: Optional[Dict]
    ) -> List[Dict]:
        """Generate remittance transactions"""
        transactions = []
        
        # Remittances flow from foreign workers back to households
        # ~5% of households receive remittances
        num_households = 10000  # Assume same as in main generation
        num_remittance_recipients = int(num_households * 0.05)
        
        for i in range(num_remittance_recipients):
            household_code = f"HH_{random.randint(1, num_households):06d}"
            
            # Remittance amount
            remittance_amount = random.uniform(500, 3000)
            
            if scenario:
                remittance_amount *= scenario.impact_multiplier
            
            transaction = {
                "source_sector_code": "FOR_REMIT",
                "target_sector_code": household_code,
                "amount": round(remittance_amount, 2),
                "currency": "USD",
                "flow_type": "remittance_inflow",
                "settlement_date": transaction_date.isoformat(),
                "event_timestamp": f"{transaction_date}T14:00:00Z",
                "is_domestic": False,
                "description": f"Remittance to {household_code}"
            }
            transactions.append(transaction)
        
        return transactions

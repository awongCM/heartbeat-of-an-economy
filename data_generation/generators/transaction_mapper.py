"""
Transaction mapper utility
Converts generator output to database schema format
"""

import uuid
from typing import Dict, Optional, List
from datetime import datetime


class TransactionMapper:
    """Maps transaction data from generators to database schema"""
    
    def __init__(self, households: List[Dict] = None, businesses: List[Dict] = None):
        """
        Initialize mapper with entity lookups
        
        Args:
            households: List of household dicts with household_id and household_code
            businesses: List of business dicts with business_id and business_code
        """
        self.household_lookup = {}
        self.business_lookup = {}
        
        if households:
            for h in households:
                self.household_lookup[h["household_code"]] = h["household_id"]
        
        if businesses:
            for b in businesses:
                self.business_lookup[b["business_code"]] = b["business_id"]
    
    def map_transaction(self, tx: Dict) -> Dict:
        """
        Map a generator transaction to database schema
        
        Input format (from generators):
        {
            "source_sector_code": "BIZ_000001" or "GOV_REVENUE" or "FOR_TRADE",
            "target_sector_code": "HH_000001" or "GOV_SPENDING",
            "amount": 1234.56,
            "currency": "LOCAL",
            "flow_type": "wage",
            "settlement_date": "2023-01-01",
            "event_timestamp": "2023-01-01T09:00:00Z",
            "is_domestic": True,
            "description": "..."
        }
        
        Output format (database):
        {
            "transaction_id": "TX_...",
            "source_entity_id": UUID or None,
            "source_entity_type": "household" | "business" | "government" | "foreign",
            "source_sector_id": None,  # Optional for now
            "target_entity_id": UUID or None,
            "target_entity_type": "household" | "business" | "government" | "foreign",
            "target_sector_id": None,  # Optional for now
            "amount": 1234.56,
            "currency": "LOCAL",
            "flow_type": "wage",
            "settlement_date": "2023-01-01",
            "event_timestamp": "2023-01-01T09:00:00Z",
            "is_domestic": True,
            "description": "...",
            "payment_channel": "bank_transfer",
            "status": "settled"
        }
        """
        source_code = tx["source_sector_code"]
        target_code = tx["target_sector_code"]
        
        # Map source
        source_entity_id, source_entity_type = self._resolve_entity(source_code)
        
        # Map target
        target_entity_id, target_entity_type = self._resolve_entity(target_code)
        
        # Generate unique transaction ID
        transaction_id = f"TX_{uuid.uuid4().hex[:16].upper()}"
        
        return {
            "transaction_id": transaction_id,
            "source_entity_id": source_entity_id,
            "source_entity_type": source_entity_type,
            "source_sector_id": None,  # Can be enhanced later with sector mapping
            "target_entity_id": target_entity_id,
            "target_entity_type": target_entity_type,
            "target_sector_id": None,  # Can be enhanced later with sector mapping
            "amount": tx["amount"],
            "currency": tx["currency"],
            "flow_type": tx["flow_type"],
            "settlement_date": tx["settlement_date"],
            "event_timestamp": tx["event_timestamp"],
            "is_domestic": tx["is_domestic"],
            "description": tx.get("description", ""),
            "payment_channel": tx.get("payment_channel", "bank_transfer"),
            "status": "settled",
            "policy_event_id": None,  # Can be added later
            "metadata": None
        }
    
    def _resolve_entity(self, code: str) -> tuple:
        """
        Resolve entity code to (entity_id, entity_type)
        
        Returns:
            (entity_id: str | None, entity_type: str)
        """
        # Household codes: HH or HH_000001
        if code.startswith("HH"):
            entity_id = self.household_lookup.get(code)
            return (entity_id, "household")
        
        # Business codes: BIZ or BIZ_000001
        if code.startswith("BIZ"):
            entity_id = self.business_lookup.get(code)
            return (entity_id, "business")
        
        # Government codes: GOV_*
        if code.startswith("GOV"):
            return (None, "government")
        
        # Foreign codes: FOR_*
        if code.startswith("FOR"):
            return (None, "foreign")
        
        # Default fallback
        return (None, "unknown")
    
    def map_batch(self, transactions: List[Dict]) -> List[Dict]:
        """Map a batch of transactions"""
        return [self.map_transaction(tx) for tx in transactions]

"""
Economic scenario manager
Manages economic scenarios and their impact on data generation
"""

from typing import Dict, Optional, List
from datetime import date
from dataclasses import dataclass


@dataclass
class EconomicScenario:
    """Represents an economic scenario/shock"""
    code: str
    name: str
    scenario_type: str
    start_date: date
    end_date: Optional[date]
    impact_multiplier: float
    affected_sectors: List[str]
    description: str


class ScenarioManager:
    """Manages economic scenarios and their effects"""
    
    def __init__(self):
        self.scenarios = self._define_scenarios()
        
    def _define_scenarios(self) -> List[EconomicScenario]:
        """Define all economic scenarios"""
        return [
            EconomicScenario(
                code="BASELINE",
                name="Baseline Economy",
                scenario_type="baseline",
                start_date=date(2023, 1, 1),
                end_date=date(2023, 3, 31),
                impact_multiplier=1.0,
                affected_sectors=[],
                description="Normal economic conditions"
            ),
            EconomicScenario(
                code="STIM_2023Q2",
                name="Q2 2023 Stimulus Package",
                scenario_type="stimulus",
                start_date=date(2023, 4, 1),
                end_date=date(2023, 6, 30),
                impact_multiplier=1.15,
                affected_sectors=["household", "business"],
                description="Government stimulus injection"
            ),
            EconomicScenario(
                code="RATE_HIKE_2023Q3",
                name="Interest Rate Increase",
                scenario_type="rate_change",
                start_date=date(2023, 7, 1),
                end_date=date(2023, 12, 31),
                impact_multiplier=0.95,
                affected_sectors=["business", "household"],
                description="Central bank rate hike reducing spending"
            ),
            EconomicScenario(
                code="PANDEMIC_SHOCK",
                name="Pandemic Shock",
                scenario_type="shock",
                start_date=date(2024, 3, 15),
                end_date=date(2024, 6, 30),
                impact_multiplier=0.70,
                affected_sectors=["household", "business", "foreign"],
                description="Economic disruption event"
            ),
            EconomicScenario(
                code="RECOVERY_2024Q3",
                name="Economic Recovery",
                scenario_type="recovery",
                start_date=date(2024, 7, 1),
                end_date=date(2024, 12, 31),
                impact_multiplier=1.10,
                affected_sectors=["household", "business"],
                description="Post-shock recovery phase"
            ),
        ]
    
    def get_active_scenario(self, target_date: date) -> Optional[EconomicScenario]:
        """Get the active scenario for a given date"""
        for scenario in self.scenarios:
            if scenario.start_date <= target_date:
                if scenario.end_date is None or target_date <= scenario.end_date:
                    return scenario
        return None
    
    def apply_scenario_impact(
        self,
        base_amount: float,
        sector: str,
        scenario: Optional[EconomicScenario]
    ) -> float:
        """Apply scenario impact to a transaction amount"""
        if scenario is None:
            return base_amount
        
        if not scenario.affected_sectors or sector in scenario.affected_sectors:
            return base_amount * scenario.impact_multiplier
        
        return base_amount

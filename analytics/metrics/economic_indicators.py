"""
Economic Indicators Module
Calculates key economic metrics from money flow data
"""

import pandas as pd
from typing import Dict
from datetime import date


class EconomicIndicators:
    """Calculates economic indicators from money flow data"""
    
    @staticmethod
    def calculate_gdp_components(df: pd.DataFrame, target_date: date) -> Dict[str, float]:
        """
        Calculate GDP components (Consumption, Investment, Government, Net Exports)
        
        Args:
            df: Money flow DataFrame
            target_date: Date for calculation
            
        Returns:
            Dictionary with GDP components
        """
        # Filter to target date
        day_data = df[df['settlement_date'] == target_date]
        
        # Consumption (household spending)
        consumption = day_data[
            (day_data['source_sector_type'] == 'household') &
            (day_data['flow_type'] == 'consumption')
        ]['amount'].sum()
        
        # Investment (business investment)
        investment = day_data[
            (day_data['flow_type'] == 'investment')
        ]['amount'].sum()
        
        # Government spending
        government = day_data[
            (day_data['source_sector_type'] == 'government')
        ]['amount'].sum()
        
        # Exports
        exports = day_data[
            (day_data['flow_type'] == 'export')
        ]['amount'].sum()
        
        # Imports
        imports = day_data[
            (day_data['flow_type'] == 'import')
        ]['amount'].sum()
        
        net_exports = exports - imports
        
        gdp = consumption + investment + government + net_exports
        
        return {
            'date': target_date,
            'consumption': consumption,
            'investment': investment,
            'government': government,
            'exports': exports,
            'imports': imports,
            'net_exports': net_exports,
            'gdp': gdp
        }
    
    @staticmethod
    def calculate_money_velocity(df: pd.DataFrame, window_days: int = 30) -> pd.DataFrame:
        """
        Calculate money velocity over time
        
        Args:
            df: Money flow DataFrame
            window_days: Rolling window size in days
            
        Returns:
            DataFrame with velocity metrics
        """
        # Group by date
        daily = df.groupby('settlement_date').agg({
            'amount': 'sum',
            'transaction_id': 'count'
        }).reset_index()
        
        # Calculate rolling metrics
        daily['rolling_sum'] = daily['amount'].rolling(window=window_days).sum()
        daily['rolling_avg'] = daily['amount'].rolling(window=window_days).mean()
        
        # Velocity approximation
        daily['velocity'] = daily['amount'] / daily['rolling_avg']
        
        return daily
    
    @staticmethod
    def calculate_trade_balance(df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate daily trade balance
        
        Args:
            df: Money flow DataFrame
            
        Returns:
            DataFrame with trade balance metrics
        """
        trade = df[df['flow_type'].isin(['export', 'import'])].copy()
        
        balance = trade.groupby(['settlement_date', 'flow_type'])['amount'].sum().unstack(fill_value=0)
        
        if 'export' not in balance.columns:
            balance['export'] = 0
        if 'import' not in balance.columns:
            balance['import'] = 0
        
        balance['trade_balance'] = balance['export'] - balance['import']
        balance['cumulative_balance'] = balance['trade_balance'].cumsum()
        
        return balance.reset_index()

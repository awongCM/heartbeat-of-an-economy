"""
Metric display components
"""

import streamlit as st
from typing import Optional, List, Dict, Any


class MetricCard:
    """Display a single metric card"""
    
    @staticmethod
    def render(
        label: str,
        value: Any,
        delta: Optional[Any] = None,
        delta_color: str = "normal",
        help_text: Optional[str] = None
    ):
        """
        Render a metric card
        
        Args:
            label: Metric label
            value: Metric value
            delta: Change value (optional)
            delta_color: 'normal', 'inverse', or 'off'
            help_text: Optional help text
        """
        st.metric(
            label=label,
            value=value,
            delta=delta,
            delta_color=delta_color,
            help=help_text
        )


class MetricGrid:
    """Display a grid of metrics"""
    
    @staticmethod
    def render(metrics: List[Dict[str, Any]], columns: int = 4):
        """
        Render a grid of metrics
        
        Args:
            metrics: List of metric dictionaries with keys:
                - label: Metric label
                - value: Metric value
                - delta: Optional change value
                - help: Optional help text
            columns: Number of columns in grid
        """
        cols = st.columns(columns)
        
        for idx, metric in enumerate(metrics):
            col_idx = idx % columns
            with cols[col_idx]:
                MetricCard.render(
                    label=metric.get('label', ''),
                    value=metric.get('value', 0),
                    delta=metric.get('delta'),
                    delta_color=metric.get('delta_color', 'normal'),
                    help_text=metric.get('help')
                )


def format_currency(value: float, decimals: int = 2) -> str:
    """Format number as currency"""
    if abs(value) >= 1_000_000_000:
        return f"${value/1_000_000_000:.{decimals}f}B"
    elif abs(value) >= 1_000_000:
        return f"${value/1_000_000:.{decimals}f}M"
    elif abs(value) >= 1_000:
        return f"${value/1_000:.{decimals}f}K"
    else:
        return f"${value:.{decimals}f}"


def format_percentage(value: float, decimals: int = 1) -> str:
    """Format number as percentage"""
    return f"{value:.{decimals}f}%"


def format_number(value: float, decimals: int = 0) -> str:
    """Format large numbers with appropriate suffix"""
    if abs(value) >= 1_000_000_000:
        return f"{value/1_000_000_000:.{decimals}f}B"
    elif abs(value) >= 1_000_000:
        return f"{value/1_000_000:.{decimals}f}M"
    elif abs(value) >= 1_000:
        return f"{value/1_000:.{decimals}f}K"
    else:
        return f"{value:.{decimals}f}"

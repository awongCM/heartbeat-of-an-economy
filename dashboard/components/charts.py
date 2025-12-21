"""
Chart components using Plotly
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Optional, List


def create_line_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    color: Optional[str] = None,
    height: int = 400
) -> go.Figure:
    """
    Create a line chart
    
    Args:
        df: DataFrame with data
        x: Column name for x-axis
        y: Column name for y-axis
        title: Chart title
        color: Optional column for color grouping
        height: Chart height in pixels
        
    Returns:
        Plotly figure
    """
    fig = px.line(
        df,
        x=x,
        y=y,
        color=color,
        title=title,
        height=height
    )
    
    fig.update_layout(
        hovermode='x unified',
        showlegend=True if color else False
    )
    
    return fig


def create_area_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    color: Optional[str] = None,
    height: int = 400
) -> go.Figure:
    """Create an area chart"""
    fig = px.area(
        df,
        x=x,
        y=y,
        color=color,
        title=title,
        height=height
    )
    
    fig.update_layout(hovermode='x unified')
    
    return fig


def create_bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    color: Optional[str] = None,
    orientation: str = 'v',
    height: int = 400
) -> go.Figure:
    """Create a bar chart"""
    fig = px.bar(
        df,
        x=x,
        y=y,
        color=color,
        title=title,
        orientation=orientation,
        height=height
    )
    
    return fig


def create_scatter_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    color: Optional[str] = None,
    size: Optional[str] = None,
    height: int = 400
) -> go.Figure:
    """Create a scatter plot"""
    fig = px.scatter(
        df,
        x=x,
        y=y,
        color=color,
        size=size,
        title=title,
        height=height
    )
    
    return fig


def create_multi_line_chart(
    df: pd.DataFrame,
    x: str,
    y_columns: List[str],
    title: str,
    y_axis_title: str = "Value",
    height: int = 400
) -> go.Figure:
    """
    Create a multi-line chart with multiple y-axis series
    """
    fig = go.Figure()
    
    for col in y_columns:
        fig.add_trace(
            go.Scatter(
                x=df[x],
                y=df[col],
                mode='lines',
                name=col
            )
        )
    
    fig.update_layout(
        title=title,
        xaxis_title=x,
        yaxis_title=y_axis_title,
        height=height,
        hovermode='x unified'
    )
    
    return fig

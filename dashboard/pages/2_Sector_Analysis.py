"""
Sector Analysis Page
Shows sector-level economic activity
"""

import streamlit as st
import pandas as pd

from components.charts import create_bar_chart, create_line_chart
from components.metrics import MetricGrid, format_currency

st.set_page_config(page_title="Sector Analysis", page_icon="🏢", layout="wide")

st.title("🏢 Sector Analysis")
st.markdown("Understand how different economic sectors interact")

st.markdown("---")

# Sector selector
sectors = [
    'All Sectors',
    'Households',
    'Businesses',
    'Government',
    'Banks',
    'Foreign Entities'
]

selected_sector = st.selectbox("Select Sector", sectors)

st.markdown("---")

# Sample sector metrics
st.subheader(f"{selected_sector} - Key Metrics")

sector_metrics = [
    {
        'label': 'Total Inflow',
        'value': format_currency(500000000),
        'delta': '+7.2%',
    },
    {
        'label': 'Total Outflow',
        'value': format_currency(480000000),
        'delta': '+5.8%',
    },
    {
        'label': 'Net Flow',
        'value': format_currency(20000000),
        'delta': '+15.3%',
    },
    {
        'label': 'Active Entities',
        'value': '10,523',
        'delta': '+142',
    }
]

MetricGrid.render(sector_metrics, columns=4)

st.markdown("---")

# Sector interaction matrix
col1, col2 = st.columns(2)

with col1:
    st.subheader("Inflow Sources")
    inflow_data = pd.DataFrame({
        'Source Sector': ['Businesses', 'Government', 'Foreign', 'Banks', 'Households'],
        'Amount': [250000, 150000, 75000, 15000, 10000]
    })
    fig_inflow = create_bar_chart(
        inflow_data,
        x='Amount',
        y='Source Sector',
        orientation='h',
        title='Top Money Inflow Sources'
    )
    st.plotly_chart(fig_inflow, use_container_width=True)

with col2:
    st.subheader("Outflow Destinations")
    outflow_data = pd.DataFrame({
        'Target Sector': ['Businesses', 'Government', 'Banks', 'Foreign', 'Households'],
        'Amount': [300000, 100000, 50000, 25000, 5000]
    })
    fig_outflow = create_bar_chart(
        outflow_data,
        x='Amount',
        y='Target Sector',
        orientation='h',
        title='Top Money Outflow Destinations'
    )
    st.plotly_chart(fig_outflow, use_container_width=True)

st.markdown("---")

# Time series
st.subheader("Sector Activity Over Time")

time_data = pd.DataFrame({
    'Date': pd.date_range('2023-01-01', '2023-12-31', freq='D'),
    'Inflow': [100000 + i * 100 for i in range(365)],
    'Outflow': [95000 + i * 95 for i in range(365)]
})

time_melted = time_data.melt(
    id_vars=['Date'],
    value_vars=['Inflow', 'Outflow'],
    var_name='Flow Direction',
    value_name='Amount'
)

fig_time = create_line_chart(
    time_melted,
    x='Date',
    y='Amount',
    color='Flow Direction',
    title=f'{selected_sector} - Daily Flow Trends'
)
st.plotly_chart(fig_time, use_container_width=True)

# Sector contribution
st.markdown("---")
st.subheader("Contribution to Economy")

contribution_data = pd.DataFrame({
    'Sector': ['Households', 'Businesses', 'Government', 'Foreign', 'Banks'],
    'GDP Contribution %': [60, 25, 10, 3, 2]
})

fig_contribution = create_bar_chart(
    contribution_data,
    x='Sector',
    y='GDP Contribution %',
    title='Sector Contribution to Economic Activity'
)
st.plotly_chart(fig_contribution, use_container_width=True)

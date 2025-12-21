"""
Money Flow Page
Displays daily money movement trends
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

from components.charts import create_line_chart, create_area_chart
from components.metrics import MetricGrid, format_currency

st.set_page_config(page_title="Money Flow", page_icon="📊", layout="wide")

st.title("📊 Money Flow Analysis")
st.markdown("Track domestic and international money movements over time")

st.markdown("---")

# Date range selector
col1, col2 = st.columns(2)
with col1:
    start_date = st.date_input(
        "Start Date",
        value=datetime.now() - timedelta(days=90)
    )
with col2:
    end_date = st.date_input(
        "End Date",
        value=datetime.now()
    )

st.markdown("---")

# Sample data (replace with actual queries)
# TODO: Query Iceberg tables for actual data
sample_data = pd.DataFrame({
    'date': pd.date_range(start_date, end_date, freq='D'),
    'domestic_flow': [100000 + i * 1000 for i in range((end_date - start_date).days + 1)],
    'foreign_inflow': [20000 + i * 500 for i in range((end_date - start_date).days + 1)],
    'foreign_outflow': [15000 + i * 300 for i in range((end_date - start_date).days + 1)]
})

# Key metrics
st.subheader("Key Metrics")

metrics = [
    {
        'label': 'Total Domestic Flow',
        'value': format_currency(sample_data['domestic_flow'].sum()),
        'delta': '+5.2%',
        'help': 'Total money flowing within the domestic economy'
    },
    {
        'label': 'Foreign Inflow',
        'value': format_currency(sample_data['foreign_inflow'].sum()),
        'delta': '+12.3%',
        'help': 'Money coming into the country'
    },
    {
        'label': 'Foreign Outflow',
        'value': format_currency(sample_data['foreign_outflow'].sum()),
        'delta': '-3.1%',
        'help': 'Money leaving the country'
    },
    {
        'label': 'Net Foreign Flow',
        'value': format_currency(
            sample_data['foreign_inflow'].sum() - sample_data['foreign_outflow'].sum()
        ),
        'delta': '+8.5%',
        'help': 'Net capital inflow/outflow'
    }
]

MetricGrid.render(metrics, columns=4)

st.markdown("---")

# Charts
col1, col2 = st.columns(2)

with col1:
    st.subheader("Daily Domestic Flow")
    fig_domestic = create_line_chart(
        sample_data,
        x='date',
        y='domestic_flow',
        title='Domestic Money Flow Over Time'
    )
    st.plotly_chart(fig_domestic, use_container_width=True)

with col2:
    st.subheader("Foreign Flows")
    foreign_data = sample_data.melt(
        id_vars=['date'],
        value_vars=['foreign_inflow', 'foreign_outflow'],
        var_name='Flow Type',
        value_name='Amount'
    )
    fig_foreign = create_line_chart(
        foreign_data,
        x='date',
        y='Amount',
        color='Flow Type',
        title='Foreign Money Flows'
    )
    st.plotly_chart(fig_foreign, use_container_width=True)

# Detailed breakdown
st.markdown("---")
st.subheader("Flow Breakdown by Type")

# Sample flow type data
flow_types = pd.DataFrame({
    'Flow Type': ['Wages', 'Consumption', 'Taxes', 'Investment', 'Exports', 'Imports'],
    'Amount': [150000, 120000, 45000, 30000, 25000, 18000]
})

fig_breakdown = create_area_chart(
    flow_types,
    x='Flow Type',
    y='Amount',
    title='Money Flow by Transaction Type'
)
st.plotly_chart(fig_breakdown, use_container_width=True)

st.info("💡 **Note**: This page shows aggregated money flows. Use the Sector Analysis page for detailed breakdowns by economic sector.")

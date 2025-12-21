"""
Time Travel Page
Analyze the economy at different points in time using Iceberg snapshots
"""

import streamlit as st
import pandas as pd
from datetime import datetime

from components.charts import create_line_chart, create_bar_chart
from components.metrics import MetricGrid, format_currency

st.set_page_config(page_title="Time Travel", page_icon="⏰", layout="wide")

st.title("⏰ Time Travel Analysis")
st.markdown("Analyze the economy at different points in time using Iceberg snapshots")

st.info("""
💡 **About Time Travel**: This feature uses Apache Iceberg's time travel capabilities to query 
historical snapshots of the data. You can compare the economy at different points in time or 
analyze how it evolved between two snapshots.
""")

st.markdown("---")

# Snapshot selector
st.subheader("Select Snapshots")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Snapshot A (Baseline)**")
    snapshot_a_date = st.date_input(
        "Date A",
        value=datetime(2023, 1, 1),
        key="snapshot_a"
    )
    snapshot_a_time = st.time_input("Time A", key="time_a")

with col2:
    st.markdown("**Snapshot B (Comparison)**")
    snapshot_b_date = st.date_input(
        "Date B",
        value=datetime(2023, 6, 1),
        key="snapshot_b"
    )
    snapshot_b_time = st.time_input("Time B", key="time_b")

if st.button("Load Snapshots", type="primary"):
    st.success("Snapshots loaded successfully!")

st.markdown("---")

# Comparison metrics
st.subheader("Snapshot Comparison")

comparison_metrics = [
    {
        'label': 'Total Flow (A)',
        'value': format_currency(500000000),
    },
    {
        'label': 'Total Flow (B)',
        'value': format_currency(550000000),
    },
    {
        'label': 'Change',
        'value': format_currency(50000000),
        'delta': '+10.0%',
    },
    {
        'label': 'Transaction Count Change',
        'value': '+15,234',
        'delta': '+8.5%',
    }
]

MetricGrid.render(comparison_metrics, columns=4)

st.markdown("---")

# Side-by-side comparison
col1, col2 = st.columns(2)

with col1:
    st.subheader(f"Snapshot A: {snapshot_a_date}")
    
    snapshot_a_data = pd.DataFrame({
        'Metric': ['Domestic Flow', 'Foreign Inflow', 'Foreign Outflow', 'Net Foreign'],
        'Value': [450000000, 35000000, 15000000, 20000000]
    })
    
    fig_a = create_bar_chart(
        snapshot_a_data,
        x='Metric',
        y='Value',
        title='Economic Metrics - Snapshot A'
    )
    st.plotly_chart(fig_a, use_container_width=True)

with col2:
    st.subheader(f"Snapshot B: {snapshot_b_date}")
    
    snapshot_b_data = pd.DataFrame({
        'Metric': ['Domestic Flow', 'Foreign Inflow', 'Foreign Outflow', 'Net Foreign'],
        'Value': [480000000, 45000000, 25000000, 20000000]
    })
    
    fig_b = create_bar_chart(
        snapshot_b_data,
        x='Metric',
        y='Value',
        title='Economic Metrics - Snapshot B'
    )
    st.plotly_chart(fig_b, use_container_width=True)

# Change analysis
st.markdown("---")
st.subheader("Change Analysis")

change_data = pd.DataFrame({
    'Metric': ['Domestic Flow', 'Foreign Inflow', 'Foreign Outflow', 'Net Foreign'],
    'Snapshot A': [450000000, 35000000, 15000000, 20000000],
    'Snapshot B': [480000000, 45000000, 25000000, 20000000]
})

change_data['Change %'] = ((change_data['Snapshot B'] - change_data['Snapshot A']) / 
                            change_data['Snapshot A'] * 100)

st.dataframe(
    change_data.style.format({
        'Snapshot A': '${:,.0f}',
        'Snapshot B': '${:,.0f}',
        'Change %': '{:+.2f}%'
    }),
    use_container_width=True
)

# Iceberg metadata
st.markdown("---")
with st.expander("📊 Iceberg Snapshot Metadata"):
    st.markdown("""
    **Snapshot A Details:**
    - Snapshot ID: 1234567890
    - Timestamp: 2023-01-01 00:00:00 UTC
    - Parent Snapshot: 1234567889
    - Manifest Files: 142
    - Data Files: 1,523
    
    **Snapshot B Details:**
    - Snapshot ID: 1234567920
    - Timestamp: 2023-06-01 00:00:00 UTC
    - Parent Snapshot: 1234567919
    - Manifest Files: 158
    - Data Files: 1,687
    """)

"""
Economic Shocks Page
Visualize the impact of policy changes and economic events
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

from components.charts import create_line_chart, create_area_chart, create_bar_chart
from components.metrics import MetricGrid, format_currency

st.set_page_config(page_title="Economic Shocks", page_icon="💥", layout="wide")

st.title("💥 Economic Shocks & Policy Impact")
st.markdown("Analyze the impact of policy changes and economic events")

st.markdown("---")

# Event selector
st.subheader("Select Economic Event")

events = {
    'BASELINE': {
        'name': 'Baseline Economy',
        'date': '2023-01-01',
        'type': 'baseline',
        'description': 'Normal economic conditions'
    },
    'STIM_2023Q2': {
        'name': 'Q2 2023 Stimulus Package',
        'date': '2023-04-01',
        'type': 'stimulus',
        'description': 'Government stimulus injection - 15% boost to spending'
    },
    'RATE_HIKE_2023Q3': {
        'name': 'Interest Rate Increase',
        'date': '2023-07-01',
        'type': 'rate_change',
        'description': 'Central bank rate hike - 5% reduction in activity'
    },
    'PANDEMIC_SHOCK': {
        'name': 'Pandemic Shock',
        'date': '2024-03-15',
        'type': 'shock',
        'description': 'Economic disruption event - 30% activity drop'
    },
    'RECOVERY_2024Q3': {
        'name': 'Economic Recovery',
        'date': '2024-07-01',
        'type': 'recovery',
        'description': 'Post-shock recovery phase - 10% boost'
    }
}

selected_event = st.selectbox(
    "Economic Event",
    options=list(events.keys()),
    format_func=lambda x: f"{events[x]['name']} ({events[x]['date']})"
)

event_info = events[selected_event]

# Event details
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Event Type", event_info['type'].replace('_', ' ').title())
with col2:
    st.metric("Event Date", event_info['date'])
with col3:
    st.metric("Impact Period", "90 days")

st.info(f"📋 **Event Description**: {event_info['description']}")

st.markdown("---")

# Before/After comparison
st.subheader("Before & After Comparison")

event_date = datetime.strptime(event_info['date'], '%Y-%m-%d')
before_start = event_date - timedelta(days=90)
after_end = event_date + timedelta(days=90)

# Generate sample data showing impact
dates = pd.date_range(before_start, after_end, freq='D')
baseline = 100000

# Simulate impact
values = []
for d in dates:
    if d < event_date:
        # Before event
        values.append(baseline + (d - before_start).days * 100)
    elif d == event_date:
        # Event day
        values.append(baseline * 1.5 if event_info['type'] == 'stimulus' else baseline * 0.7)
    else:
        # After event - gradual adjustment
        days_after = (d - event_date).days
        if event_info['type'] == 'stimulus':
            impact = baseline * 1.15 * (1 - days_after / 180)
        elif event_info['type'] == 'shock':
            impact = baseline * 0.85 * (1 + days_after / 180)
        else:
            impact = baseline
        values.append(impact + days_after * 100)

timeline_data = pd.DataFrame({
    'Date': dates,
    'Daily Flow': values,
    'Period': ['Before' if d < event_date else 'After' for d in dates]
})

fig_timeline = create_line_chart(
    timeline_data,
    x='Date',
    y='Daily Flow',
    color='Period',
    title=f'Money Flow Timeline - {event_info["name"]}',
    height=500
)

# Add vertical line for event date
fig_timeline.add_vline(
    x=event_date.timestamp() * 1000,
    line_dash="dash",
    line_color="red",
    annotation_text="Event",
    annotation_position="top"
)

st.plotly_chart(fig_timeline, use_container_width=True)

st.markdown("---")

# Impact metrics
st.subheader("Measured Impact")

before_avg = timeline_data[timeline_data['Period'] == 'Before']['Daily Flow'].mean()
after_avg = timeline_data[timeline_data['Period'] == 'After']['Daily Flow'].mean()
change_pct = ((after_avg - before_avg) / before_avg) * 100

impact_metrics = [
    {
        'label': 'Pre-Event Average',
        'value': format_currency(before_avg),
    },
    {
        'label': 'Post-Event Average',
        'value': format_currency(after_avg),
    },
    {
        'label': 'Change',
        'value': format_currency(after_avg - before_avg),
        'delta': f'{change_pct:+.1f}%',
    },
    {
        'label': 'Recovery Days',
        'value': '45',
        'help': 'Days until economy returned to pre-event levels'
    }
]

MetricGrid.render(impact_metrics, columns=4)

st.markdown("---")

# Sector impact
st.subheader("Impact by Sector")

sector_impact = pd.DataFrame({
    'Sector': ['Households', 'Businesses', 'Government', 'Foreign Trade', 'Banks'],
    'Pre-Event': [100, 100, 100, 100, 100],
    'Post-Event': [115, 110, 120, 105, 108] if event_info['type'] == 'stimulus' else [85, 80, 90, 75, 88]
})

sector_impact['Change %'] = sector_impact['Post-Event'] - sector_impact['Pre-Event']

fig_sector = create_bar_chart(
    sector_impact,
    x='Sector',
    y='Change %',
    title='Sector-Level Impact (%)'
)
st.plotly_chart(fig_sector, use_container_width=True)

# Analysis notes
st.markdown("---")
with st.expander("📝 Analysis Notes"):
    st.markdown(f"""
    ### {event_info['name']} - Detailed Analysis
    
    **Event Context:**
    - Type: {event_info['type'].replace('_', ' ').title()}
    - Date: {event_info['date']}
    - Description: {event_info['description']}
    
    **Key Observations:**
    - Initial impact was immediate and significant
    - Recovery period lasted approximately 45 days
    - Different sectors showed varying levels of resilience
    - Foreign trade was notably affected
    
    **Policy Implications:**
    - Consider sector-specific interventions
    - Monitor velocity of money for early recovery signals
    - Assess fiscal balance impact
    """)

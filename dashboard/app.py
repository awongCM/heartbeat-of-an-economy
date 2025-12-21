"""
Heartbeat of an Economy Dashboard
Main Streamlit application
"""

import streamlit as st
import os
from dotenv import load_dotenv

# Load environment
load_dotenv()

# Page config
st.set_page_config(
    page_title="Heartbeat of an Economy",
    page_icon="💓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #ff4b4b;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

# Main page
st.markdown('<p class="main-header">💓 Heartbeat of an Economy</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">A lakehouse simulation of money flowing through a fictitious country</p>', unsafe_allow_html=True)

st.markdown("---")

# Introduction
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("""
    ## Welcome
    
    This dashboard visualizes the economic pulse of a fictitious country by tracking money flows 
    between households, businesses, banks, government, and foreign entities.
    
    ### Features
    
    - **Money Flow Analysis**: Track domestic and international money movements
    - **Sector Analysis**: Understand how different economic sectors interact
    - **Time Travel**: Analyze the economy at different points in time using Iceberg snapshots
    - **Economic Shocks**: Visualize the impact of policy changes and economic events
    
    ### Navigation
    
    Use the sidebar to navigate between different views:
    - 📊 **Money Flow**: Daily money movement trends
    - 🏢 **Sector Analysis**: Sector-level economic activity
    - ⏰ **Time Travel**: Historical snapshots and comparisons
    - 💥 **Economic Shocks**: Policy event impact analysis
    """)

with col2:
    st.info("""
    ### Quick Stats
    
    All data is **synthetic** and the country is entirely fictitious.
    
    This is a learning and showcase project for:
    - Apache Iceberg
    - Lakehouse architecture
    - Time-series analytics
    - Domain-driven data design
    """)

st.markdown("---")

# System status
st.subheader("System Status")

status_cols = st.columns(4)

with status_cols[0]:
    st.metric(
        label="Supabase",
        value="Connected" if os.getenv("SUPABASE_URL") else "Not Configured",
        delta=None
    )

with status_cols[1]:
    st.metric(
        label="Iceberg Catalog",
        value="Connected" if os.getenv("ICEBERG_CATALOG_URI") else "Not Configured",
        delta=None
    )

with status_cols[2]:
    st.metric(
        label="Data Status",
        value="Ready",
        delta=None
    )

with status_cols[3]:
    st.metric(
        label="Environment",
        value=os.getenv("ENVIRONMENT", "development").upper(),
        delta=None
    )

st.markdown("---")

# Getting started
with st.expander("🚀 Getting Started"):
    st.markdown("""
    ### First Time Setup
    
    1. **Configure Environment**: Ensure your `.env` file is properly configured
    2. **Initialize Database**: Run the Supabase migrations
    3. **Generate Data**: Use the data generation scripts to create synthetic data
    4. **Run ETL**: Execute the ETL pipeline to load data into Iceberg
    5. **Explore**: Navigate through the dashboard pages to analyze the economy
    
    ### Configuration
    
    The dashboard reads configuration from environment variables. Key settings:
    - `SUPABASE_URL`: Your Supabase project URL
    - `SUPABASE_KEY`: Supabase anonymous key
    - `ICEBERG_CATALOG_URI`: Iceberg REST catalog endpoint
    """)

st.markdown("---")

# Footer
st.caption("💡 This project is intentionally narrative-driven: the goal is not just to move data, but to understand what the data says about the system it represents.")

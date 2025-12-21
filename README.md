# 💓 Heartbeat of an Economy

_A lakehouse simulation of money flowing through a fictitious country_

---

## Overview

**Heartbeat of an Economy** is a learning and showcase project that simulates the **economic pulse of a fictitious country** by tracking how money flows between households, businesses, banks, government, and foreign entities.

Using **Supabase**, **ETL pipelines**, and **Apache Iceberg**, the project models domestic and international money movement over time and enables **time-travel analysis** of economic shocks, policy changes, and structural shifts.

All data is **synthetic**. The country, institutions, and scenarios are entirely fictitious.

---

## Why this project?

Most data engineering demos focus on _pipelines_.

This project focuses on **meaning**.

It answers questions such as:

- How fast is money circulating in the economy?
- Is capital flowing into or out of the country?
- What happens before and after a policy shock?
- How do domestic spending and foreign trade interact?

This framing mirrors real-world banking, macroeconomic, and regulatory thinking — without using sensitive data.

---

## Architecture (Conceptual)

```
Supabase (Postgres)
├─ Transactional economic events
├─ Households, businesses, banks, government
↓
ETL / Incremental Processing
├─ Extract & transform money movement events
↓
Apache Iceberg (Lakehouse)
├─ Immutable economic ledger
├─ Time travel & snapshots
↓
Analytics
├─ Trino / DuckDB
├─ Streamlit dashboards
```

---

## Core Design Principles

- **Money flow is the primary fact**
- Everything else provides **economic context**
- Append-only, time-series friendly
- Designed to highlight Iceberg strengths:
  - Snapshots
  - Time travel
  - Incremental reads
  - Schema evolution

---

## Core Data Model

At the center of the system is a single fact table:

### `fact_money_flow`

Every movement of money — domestic or international — is recorded here.

Key concepts captured:

- Amount, currency, and direction
- Source and target economic sectors
- Domestic vs foreign flow
- Payment channel
- Policy or shock attribution
- Event time vs settlement time

This enables:

- GDP-style aggregation
- Balance of payments analysis
- Capital flow monitoring
- Velocity of money calculations

Supporting dimension tables include:

- `dim_sector`
- `dim_country`
- `dim_currency`
- `dim_policy_event`

Derived snapshot tables provide executive-ready metrics:

- `snapshot_economy_daily`
- `snapshot_sector_daily`

> Full Iceberg DDL definitions live in the `/iceberg` directory.

---

## Economic Scenarios

The system is designed to simulate **macroeconomic events** that alter money flow patterns, such as:

- Pandemic demand shock
- Government stimulus package
- Interest rate tightening
- Currency devaluation
- Trade imbalance or capital flight

Each scenario modifies transactional behaviour upstream and can be analyzed **before and after** using Iceberg time travel.

---

## Guided Exploration: Four Capability Walkthroughs

This project is best explored as a **set of progressive capabilities**, not just static code.

### 1️⃣ Generate Realistic Economic Seed Data

Goal:

- Populate Supabase with synthetic but realistic money movements.

What this demonstrates:

- Operational vs analytical separation
- Transactional modelling of an economy
- Data generation aligned to business meaning

Suggested focus:

- Households earning wages and spending
- Businesses paying wages and taxes
- Government collecting taxes and spending
- Cross-border imports, exports, and remittances

---

### 2️⃣ Build Incremental ETL into Apache Iceberg

Goal:

- Move economic events into an immutable lakehouse ledger.

What this demonstrates:

- Append-only fact modelling
- Incremental ingestion patterns
- Partitioning for time-series analysis
- Data lineage via ingestion timestamps

Suggested focus:

- Settlement-date partitioning
- Idempotent loads
- Schema evolution readiness

---

### 3️⃣ Create Analytical Queries & Economic Metrics

Goal:

- Turn raw money flows into **economic signals**.

What this demonstrates:

- Domain-driven analytics
- Translating economics into SQL
- Analytical modelling on Iceberg tables

Example questions:

- Net capital inflow vs outflow
- Domestic money velocity trends
- Government fiscal balance
- Sector-level net contribution

Suggested tools:

- Trino
- DuckDB (local exploration)

---

### 4️⃣ Demonstrate Iceberg Time Travel & Shock Analysis

Goal:

- Show how the economy changes over time and across events.

What this demonstrates:

- Iceberg snapshots
- Point-in-time analysis
- Policy impact assessment

Example analysis:

- Economy before vs after a stimulus package
- Capital movement during a currency shock
- Spending behaviour during a simulated recession

This is where the **"heartbeat" metaphor becomes visible**.

---

## Visualisation

A lightweight dashboard (e.g. Streamlit) can be used to show:

- Daily net money flow
- Domestic vs foreign movement
- Sector contribution over time
- Economic shocks annotated on charts

The dashboard is intentionally simple — the focus is on **data modelling and meaning**, not UI complexity.

---

## Learning Outcomes

By working through this project, you will practice:

- Apache Iceberg lakehouse modelling
- Incremental ETL design
- Time-series economic analytics
- Domain-driven data design
- Bridging banking concepts with modern data stacks

---

## Who this project is for

- Data Engineers exploring Iceberg seriously
- Software Engineers moving toward Staff / Principal roles
- Banking & financial services technologists
- Anyone interested in **data systems that tell a story**

---

## Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- Supabase account (or local setup)
- Basic understanding of lakehouse concepts

### Setup

1. Clone the repository

```bash
git clone <your-repo-url>
cd heartbeat-of-an-economy
```

2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. Configure environment

```bash
cp .env.example .env
# Edit .env with your Supabase credentials
```

4. Start infrastructure

```bash
docker-compose up -d
```

5. Initialize Supabase schema

```bash
python -m scripts.init_supabase
```

6. Generate seed data

```bash
python -m data_generation.generate_seed_data
```

7. Run ETL pipeline

```bash
python -m etl.run_pipeline
```

8. Launch dashboard

```bash
streamlit run dashboard/app.py
```

---

## Project Structure

```
heartbeat-of-an-economy/
├── README.md
├── requirements.txt
├── pyproject.toml
├── .env.example
├── .gitignore
├── docker-compose.yml
├── config/
│   ├── supabase.yml
│   ├── iceberg.yml
│   └── pipeline.yml
├── supabase/
│   ├── migrations/
│   │   ├── 001_initial_schema.sql
│   │   ├── 002_money_flow_tables.sql
│   │   └── 003_seed_reference_data.sql
│   └── seed/
│       └── reference_data.sql
├── iceberg/
│   ├── ddl/
│   │   ├── fact_money_flow.sql
│   │   ├── dim_sector.sql
│   │   ├── dim_country.sql
│   │   ├── dim_currency.sql
│   │   ├── dim_policy_event.sql
│   │   ├── snapshot_economy_daily.sql
│   │   └── snapshot_sector_daily.sql
│   └── catalog_config.yml
├── data_generation/
│   ├── __init__.py
│   ├── generate_seed_data.py
│   ├── generators/
│   │   ├── __init__.py
│   │   ├── household.py
│   │   ├── business.py
│   │   ├── government.py
│   │   ├── foreign_trade.py
│   │   └── scenarios.py
│   └── config/
│       └── generation_params.yml
├── etl/
│   ├── __init__.py
│   ├── run_pipeline.py
│   ├── extractors/
│   │   ├── __init__.py
│   │   └── supabase_extractor.py
│   ├── transformers/
│   │   ├── __init__.py
│   │   ├── money_flow_transformer.py
│   │   └── aggregation_transformer.py
│   ├── loaders/
│   │   ├── __init__.py
│   │   └── iceberg_loader.py
│   └── utils/
│       ├── __init__.py
│       ├── checkpoint.py
│       └── validation.py
├── analytics/
│   ├── queries/
│   │   ├── capital_flows.sql
│   │   ├── money_velocity.sql
│   │   ├── fiscal_balance.sql
│   │   └── sector_analysis.sql
│   ├── notebooks/
│   │   ├── 01_exploratory_analysis.ipynb
│   │   ├── 02_time_travel_demo.ipynb
│   │   └── 03_scenario_impact.ipynb
│   └── metrics/
│       ├── __init__.py
│       └── economic_indicators.py
├── dashboard/
│   ├── app.py
│   ├── pages/
│   │   ├── 1_Money_Flow.py
│   │   ├── 2_Sector_Analysis.py
│   │   ├── 3_Time_Travel.py
│   │   └── 4_Economic_Shocks.py
│   └── components/
│       ├── __init__.py
│       ├── charts.py
│       └── metrics.py
├── scripts/
│   ├── init_supabase.py
│   ├── create_iceberg_tables.py
│   └── run_scenario.py
├── tests/
│   ├── __init__.py
│   ├── test_data_generation.py
│   ├── test_etl.py
│   └── test_analytics.py
└── docs/
    ├── ARCHITECTURE.md
    ├── DATA_MODEL.md
    ├── ETL_DESIGN.md
    ├── SCENARIOS.md
    └── WALKTHROUGHS.md
```

---

## Disclaimer

All data is synthetic.  
The country, institutions, and scenarios are fictitious.  
This project is for **educational and demonstration purposes only**.

---

## Future Extensions (Optional)

- AI-based anomaly detection on money flows
- Economic stress index feature engineering
- LLM-generated policy summaries
- Regulatory-style reporting views

---

💡 _This project is intentionally narrative-driven: the goal is not just to move data, but to understand what the data says about the system it represents._

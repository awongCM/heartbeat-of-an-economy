# 💓 Heartbeat of an Economy

_A lakehouse simulation of money economics flowing through a fictitious country_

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
- **Java 17+** (for Spark mode) - Check with `java -version`
  - Install via SDKMAN: `sdk install java 17.0.13-amzn` or
  - Install via Homebrew: `brew install openjdk@17`
- Docker & Docker Compose
- Supabase CLI (`brew install supabase/tap/supabase` on macOS)
- Basic understanding of lakehouse concepts

### Step 1: Clone & Setup Python

```bash
git clone <your-repo-url>
cd heartbeat-of-an-economy

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Verify virtual environment is active (should show venv path)
which python  # Should show: /path/to/heartbeat-of-an-economy/venv/bin/python

# Basic installation (pandas-based ETL)
pip install -r requirements.txt

# OR with Spark support for large-scale processing
pip install -e ".[spark]"
```

> **Note**: Spark support is optional. Use it for large-scale reprocessing (>10M records) or historical backfills. See [docs/SPARK_INTEGRATION.md](docs/SPARK_INTEGRATION.md) for details.

### Step 2: Configure Environment

```bash
cp .env.example .env
```

The `.env` file includes:

- `USE_SUPABASE=true` (use Supabase CLI, not docker-compose postgres)
- `SUPABASE_URL` and `SUPABASE_KEY` (auto-configured by Supabase CLI)
- Iceberg catalog settings

No changes needed for local development — defaults work out-of-the-box.

### Step 3: Start Local Infrastructure

**Terminal 1 — Start Supabase (transactional database)**

```bash
supabase start -x vector
```

This starts:

- PostgreSQL on `localhost:5432`
- Supabase Studio on `http://localhost:54321`
- Auto-runs all migrations from `supabase/migrations/`

**What migrations do:**

- **001_initial_schema.sql** — Creates tables (`households`, `businesses`, `money_flow_events`, etc.)
- **002_money_flow_tables.sql** — Creates fact and dimension tables with indexes
- **003_seed_reference_data.sql** — Seeds immutable reference data:
  - Countries (FIC, USA, EUR, GBR)
  - Sectors (household, business, government, bank, foreign)
  - Policy events (baseline, stimulus, shocks, recovery)

Wait for the prompt `Seeding data...` to complete.

**Terminal 2 — Start Iceberg + MinIO + Trino (lakehouse stack)**

```bash
docker-compose up -d minio iceberg-rest trino
```

This starts three services:

| Service                  | Purpose                                          | Access                                                               |
| ------------------------ | ------------------------------------------------ | -------------------------------------------------------------------- |
| **MinIO**                | S3-compatible object storage (data lake backend) | `http://localhost:9000` (user: `minioadmin`, password: `minioadmin`) |
| **Iceberg REST Catalog** | Metadata catalog for Iceberg tables              | `http://localhost:8181` (internal, consumed by ETL/Trino)            |
| **Trino**                | Query engine for SQL analytics on Iceberg        | `http://localhost:8080` (Trino UI)                                   |

**Verify services are running:**

```bash
docker ps | grep heartbeat
# Should show: heartbeat-minio, heartbeat-iceberg-rest, heartbeat-trino
```

### Step 4: Generate Seed Data (Economic Entities & Transactions)

This step is **separate from migrations**. While migrations created the schema and reference data, this creates the actual economic simulation data.

```bash
python -m data_generation.generate_seed_data
```

This generates and populates Supabase with:

- 10,000 synthetic households (with income profiles, spending patterns) ✓
- 1,000 synthetic businesses (with revenue/expense cycles) ✓
- 2 years of daily economic transactions (~500K-1M money flow records) ✓

**Note:** Full 2-year generation may take 20-30 minutes. For testing, set shorter date ranges in `.env`:

```bash
SEED_START_DATE=2023-01-01
SEED_END_DATE=2023-01-31  # Just January for quick testing
```

**Verify in Supabase Studio** (`http://localhost:54321`) → **SQL Editor**:

```sql
SELECT COUNT(*) FROM households;        -- Should be ~10,000
SELECT COUNT(*) FROM businesses;        -- Should be ~1,000
SELECT COUNT(*) FROM money_flow_events; -- Should be ~100K-1M depending on date range
```

**If you see "duplicate key" errors:**

The data already exists from a previous run. Clear it first:

```bash
# Option 1: Full reset (re-runs migrations)
supabase db reset --yes

# Option 2: Quick clear (keeps schema)
psql "postgresql://postgres:postgres@127.0.0.1:54322/postgres" \
  -c "TRUNCATE households, businesses, money_flow_events CASCADE;"
```

Then re-run data generation.

### Step 5: Run ETL Pipeline (Initial Load)

```bash
# Default (pandas-based, recommended for initial setup)
python -m etl.run_pipeline full

# OR with Spark for large initial loads
python -m etl.run_pipeline full --execution-mode spark
```

This:

1. **Extracts** all records from Supabase `money_flow_events` table
2. **Transforms** them (adds metadata, deduplicates)
3. **Loads** into Iceberg table (written to MinIO)
4. **Saves checkpoint** for next incremental run

> **Execution modes**: Use `pandas` (default) for normal loads. Use `spark` for large-scale processing (>10M records). See [Spark Integration Guide](docs/SPARK_INTEGRATION.md).

After completion, check **MinIO** (`http://localhost:9000`):

- Navigate to the `warehouse/` bucket
- You'll see Iceberg table files (Parquet data + metadata)

### Step 5b: Incremental Data Generation & ETL (Simulating New Data)

After initial setup, you can simulate new data arriving and process it incrementally:

#### Generate New Transactions for Additional Dates

```bash
# Generate next week's data (Jan 8-14)
python scripts/generate_incremental_data.py \
  --start-date 2023-01-08 \
  --end-date 2023-01-14
```

**What this does:**

- Fetches existing households and businesses from database
- Generates new transactions for the specified date range
- Inserts into Supabase `money_flow_events` table
- Does NOT recreate entities (reuses existing ones)

#### Run Incremental ETL

```bash
# Process only NEW records since last checkpoint
python -m etl.run_pipeline
```

**What happens:**

1. Checks checkpoint file (`checkpoints/money_flow_events.json`)
2. Extracts only records created **after** last checkpoint timestamp
3. Transforms and validates the new data
4. Loads to Iceberg (appends to existing table)
5. Saves new checkpoint for next run

#### Verify Incremental Load

```bash
# Check total records in Iceberg
docker exec heartbeat-trino trino --execute "
SELECT COUNT(*) as total_records
FROM iceberg.heartbeat_economy.fact_money_flow"

# Check date range
docker exec heartbeat-trino trino --execute "
SELECT MIN(settlement_date), MAX(settlement_date), COUNT(*)
FROM iceberg.heartbeat_economy.fact_money_flow"
```

#### Full vs Incremental Mode

| Mode            | Command                                      | When to Use                          | What It Does                                    |
| --------------- | -------------------------------------------- | ------------------------------------ | ----------------------------------------------- |
| **Full**        | `python -m etl.run_pipeline full`            | Initial load, backfill, reprocessing | Extracts ALL records from Supabase              |
| **Incremental** | `python -m etl.run_pipeline`                 | Regular operations                   | Extracts only NEW records since last checkpoint |
| **Reprocess**   | `python -m etl.run_pipeline reprocess --...` | Large historical backfills           | Batch processing with Spark (multi-year data)   |

> **For large-scale reprocessing**: Use the Spark-based reprocessing mode. Example:
>
> ```bash
> python -m scripts.run_large_scale_reprocessing \
>   --start-date 2020-01-01 \
>   --end-date 2024-12-31 \
>   --batch-size-days 30
> ```
>
> See [Spark Integration Guide](docs/SPARK_INTEGRATION.md) for details.

#### Checkpoint Management

```bash
# View current checkpoint
cat checkpoints/money_flow_events.json

# Clear checkpoint to reprocess all data
rm checkpoints/money_flow_events.json
python -m etl.run_pipeline full
```

#### Simulate Multiple Days (Loop Example)

```bash
# Generate and process a month of data (Jan 8-31)
for week in "2023-01-08 2023-01-14" \
            "2023-01-15 2023-01-21" \
            "2023-01-22 2023-01-28" \
            "2023-01-29 2023-01-31"; do
  set -- $week
  python scripts/generate_incremental_data.py --start-date $1 --end-date $2
  python -m etl.run_pipeline
done
```

### Step 6: Query Iceberg via Trino

Trino is now connected to your Iceberg data lake and ready to query!

#### Option 1: Docker CLI (Quick Queries)

```bash
docker exec heartbeat-trino trino --execute "YOUR_SQL_QUERY_HERE"
```

**Example:**

```bash
docker exec heartbeat-trino trino --execute "
SELECT
  settlement_date,
  source_entity_type,
  target_entity_type,
  flow_type,
  SUM(amount) as total_flow,
  COUNT(*) as transaction_count
FROM iceberg.heartbeat_economy.fact_money_flow
GROUP BY settlement_date, source_entity_type, target_entity_type, flow_type
ORDER BY settlement_date DESC, total_flow DESC
LIMIT 10"
```

#### Option 2: Interactive Trino CLI

```bash
docker exec -it heartbeat-trino trino
```

Then run queries interactively:

```sql
USE iceberg.heartbeat_economy;

-- Check data availability
SELECT COUNT(*) FROM fact_money_flow;

-- Daily transaction volume
SELECT settlement_date, COUNT(*) as txn_count, SUM(amount) as daily_flow
FROM fact_money_flow
GROUP BY settlement_date
ORDER BY settlement_date DESC;

-- Money flow by type
SELECT flow_type, SUM(amount) as total, COUNT(*) as count
FROM fact_money_flow
GROUP BY flow_type
ORDER BY total DESC;

-- Exit with CTRL+D or type: quit;
```

#### Option 3: Trino Web UI

Open in browser: **http://localhost:8080**

Features:

- View running/completed queries
- See query execution plans
- Monitor cluster performance
- Browse catalogs and schemas

#### Option 4: Python Client

Install the Trino Python client:

```bash
pip install trino
```

Run queries from Python:

```python
from trino.dbapi import connect

conn = connect(
    host='localhost',
    port=8080,
    catalog='iceberg',
    schema='heartbeat_economy'
)

cur = conn.cursor()
cur.execute('SELECT COUNT(*) FROM fact_money_flow')
print(f"Total transactions: {cur.fetchone()[0]}")

# Aggregate query
cur.execute("""
    SELECT flow_type, SUM(amount) as total
    FROM fact_money_flow
    GROUP BY flow_type
    ORDER BY total DESC
""")
for row in cur.fetchall():
    print(f"{row[0]}: ${row[1]:,.2f}")
```

#### Option 5: SQL Script Files

Create a query file:

```bash
cat > my_query.sql << 'EOF'
SELECT
  flow_type,
  source_entity_type,
  target_entity_type,
  SUM(amount) as total,
  COUNT(*) as count
FROM iceberg.heartbeat_economy.fact_money_flow
WHERE settlement_date >= DATE '2023-01-01'
GROUP BY flow_type, source_entity_type, target_entity_type
ORDER BY total DESC
LIMIT 20;
EOF

# Run it
docker exec heartbeat-trino trino < my_query.sql
```

#### Useful Trino Commands

```sql
-- List all catalogs
SHOW CATALOGS;

-- List schemas in Iceberg catalog
SHOW SCHEMAS IN iceberg;

-- List tables
SHOW TABLES IN iceberg.heartbeat_economy;

-- Describe table structure
DESCRIBE iceberg.heartbeat_economy.fact_money_flow;

-- Show table statistics
SHOW STATS FOR iceberg.heartbeat_economy.fact_money_flow;

-- View table properties (Iceberg-specific)
SELECT * FROM iceberg.heartbeat_economy."fact_money_flow$properties";

-- View snapshots (time-travel)
SELECT * FROM iceberg.heartbeat_economy."fact_money_flow$snapshots";
```

#### Example Analytical Queries

**Daily Economic Activity:**

```sql
SELECT
  settlement_date,
  is_domestic,
  SUM(CASE WHEN flow_type = 'wage' THEN amount ELSE 0 END) as wages,
  SUM(CASE WHEN flow_type = 'consumption' THEN amount ELSE 0 END) as consumption,
  SUM(CASE WHEN flow_type = 'tax_payment' THEN amount ELSE 0 END) as taxes,
  SUM(amount) as total_flow
FROM iceberg.heartbeat_economy.fact_money_flow
GROUP BY settlement_date, is_domestic
ORDER BY settlement_date DESC;
```

**Sector-to-Sector Flows:**

```sql
SELECT
  source_entity_type as from_sector,
  target_entity_type as to_sector,
  flow_type,
  SUM(amount) as total_flow,
  COUNT(*) as transaction_count,
  AVG(amount) as avg_transaction
FROM iceberg.heartbeat_economy.fact_money_flow
GROUP BY source_entity_type, target_entity_type, flow_type
ORDER BY total_flow DESC;
```

**Domestic vs Foreign Trade Balance:**

```sql
SELECT
  settlement_date,
  SUM(CASE WHEN flow_type = 'export_revenue' THEN amount ELSE 0 END) as exports,
  SUM(CASE WHEN flow_type = 'import_cost' THEN amount ELSE 0 END) as imports,
  SUM(CASE WHEN flow_type = 'export_revenue' THEN amount ELSE 0 END) -
  SUM(CASE WHEN flow_type = 'import_cost' THEN amount ELSE 0 END) as trade_balance
FROM iceberg.heartbeat_economy.fact_money_flow
WHERE is_domestic = false
GROUP BY settlement_date
ORDER BY settlement_date;
```

**Time-Travel Query (requires multiple snapshots):**

```sql
-- Query data as of a specific snapshot
SELECT COUNT(*), SUM(amount)
FROM iceberg.heartbeat_economy.fact_money_flow
FOR VERSION AS OF 12345678901234567890;

-- Query data as of specific timestamp
SELECT COUNT(*), SUM(amount)
FROM iceberg.heartbeat_economy.fact_money_flow
FOR TIMESTAMP AS OF TIMESTAMP '2023-01-15 00:00:00 UTC';
```

---

**Catalog Structure:**

- **Catalog:** `iceberg`
- **Schema/Database:** `heartbeat_economy`
- **Table:** `fact_money_flow`

**Available Columns:**

```
event_id, transaction_id, event_timestamp, settlement_date,
amount, currency, source_entity_id, source_entity_type,
target_entity_id, target_entity_type, flow_type, is_domestic,
payment_channel, status, description, ingestion_timestamp,
source_system, and more...
```

Use `DESCRIBE iceberg.heartbeat_economy.fact_money_flow` to see the full schema.

### Step 7: Launch Dashboard

```bash
streamlit run dashboard/app.py
```

Opens interactive dashboard at `http://localhost:8501`

Pages included:

- **Money Flow**: Daily aggregated flows by sector
- **Sector Analysis**: Comparative sector health metrics
- **Time Travel**: Compare economy states before/after shocks
- **Economic Shocks**: Policy impact visualization

---

## Service Architecture Reference

### Data Flow

```
Supabase (transactional)
    ↓
ETL Pipeline (extract, transform, validate)
    ↓
Iceberg Lakehouse
    ↓
MinIO (object storage)
    ↓
Trino / Streamlit (analytics & visualization)
```

### When to Use Each Service

| Service                  | Purpose                                        | When to Access                                               |
| ------------------------ | ---------------------------------------------- | ------------------------------------------------------------ |
| **Supabase**             | Source of truth for generated transactions     | During data generation, debugging ETL extraction issues      |
| **MinIO**                | Data lake backend (stores actual Iceberg data) | Verify ETL successfully wrote data                           |
| **Iceberg REST Catalog** | Metadata layer (table schemas, snapshots)      | Not user-facing; used internally by ETL & Trino              |
| **Trino**                | Interactive SQL queries on Iceberg             | Ad-hoc analysis, performance testing                         |
| **Streamlit**            | Executive-friendly dashboards                  | Business metrics, time-travel analysis, scenario comparisons |

### Troubleshooting

**"Connection refused" errors:**

```bash
# Check which services are running
docker ps | grep heartbeat

# Restart a service
docker-compose restart minio iceberg-rest trino
```

**"No new data to process" (empty ETL):**

```bash
# Verify data exists in Supabase
# Open Supabase Studio → SQL Editor → SELECT COUNT(*) FROM money_flow_events

# If empty, re-run data generation
python -m data_generation.generate_seed_data

# Clear ETL checkpoint (to re-process all data)
rm -f checkpoints/money_flow_events.json
python -m etl.run_pipeline full
```

**MinIO buckets are empty after ETL:**

- MinIO only gets populated after ETL successfully loads to Iceberg
- Run `python -m etl.run_pipeline full` first
- Then check MinIO (`http://localhost:9000/minio/browser/warehouse/`)

**Trino query fails ("Error processing metadata for table"):**

This usually means Trino can't access MinIO. Check:

1. **Verify Trino has S3 credentials:**

```bash
docker exec heartbeat-trino env | grep AWS
# Should show: AWS_ACCESS_KEY_ID=minioadmin, AWS_SECRET_ACCESS_KEY=minioadmin
```

2. **Check Trino catalog configuration:**

```bash
cat config/trino/catalog/iceberg.properties
# Should include: fs.native-s3.enabled=true, s3.endpoint=http://minio:9000
```

3. **Restart Trino after config changes:**

```bash
docker-compose restart trino
# Wait 20 seconds for Trino to become healthy
docker ps | grep trino  # Status should show (healthy)
```

4. **Test basic connectivity:**

```bash
# Can Trino see the table schema?
docker exec heartbeat-trino trino --execute "DESCRIBE iceberg.heartbeat_economy.fact_money_flow"

# Can MinIO be accessed from Trino container?
docker exec heartbeat-trino curl -I http://minio:9000/minio/health/live
```

**Trino query hangs or times out:**

```bash
# Check Trino logs
docker logs heartbeat-trino | tail -50

# Check if Trino is healthy
curl http://localhost:8080/v1/info

# Restart if needed
docker-compose restart trino
```

**"pyiceberg_core needs to be installed" error:**

```bash
pip install "pyiceberg[pyiceberg-core]"
```

**Iceberg table creation fails with AWS region error:**

Ensure `.env` has:

```
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=minioadmin
AWS_SECRET_ACCESS_KEY=minioadmin
```

Then restart services:

```bash
docker-compose down
docker-compose up -d minio iceberg-rest trino
```

**Data generation "duplicate key" errors:**

Reset the database first:

```bash
supabase db reset --yes
# Then re-run
python -m data_generation.generate_seed_data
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

# Copilot Instructions: Heartbeat of an Economy

## Project Overview

This is a **lakehouse simulation** of money flowing through a fictitious country. The project demonstrates Apache Iceberg time-travel capabilities through economic modeling, NOT a production finance system. All data is synthetic.

**Core Architecture**: Supabase (transactional) → ETL Pipeline → Apache Iceberg (analytical) → Streamlit Dashboard

## Critical Concepts

### Money Flow is the Single Source of Truth

Everything centers on `fact_money_flow` — an immutable, append-only ledger of all money movements. Don't think in terms of account balances; think in terms of flows over time.

- Each row = one money movement event (wages, consumption, taxes, imports/exports, etc.)
- Partitioned by `settlement_date` for time-travel queries
- Never update/delete; always append new events
- See [docs/DATA_MODEL.md](docs/DATA_MODEL.md) for full schema

### Economic Sectors (Not Traditional Accounts)

Transactions flow between 5 sector types: `household`, `business`, `government`, `bank`, `foreign`. Sectors follow SCD Type 2 (slowly changing dimensions) in `dim_sector`.

### Append-Only Architecture

All Iceberg writes use `write_mode: append`. No updates or deletes. This enables:

- Full audit trail
- Time-travel to any historical state
- Simplified reasoning about data lineage

## Development Workflows

### Running the ETL Pipeline

```bash
# Incremental load (default) - processes new data since last checkpoint
python -m etl.run_pipeline

# Full load/backfill - processes all data in date range
python -m etl.run_pipeline full
```

**Checkpointing**: ETL tracks last successful run in `./checkpoints/` (JSON files). Incremental runs use `CheckpointManager` to extract only new records based on `created_at` timestamp.

### Generating Synthetic Data

```bash
# Generate data with default parameters
python -m data_generation.generate_seed_data

# With custom date range and scenarios
python -m data_generation.generate_seed_data --start-date 2023-01-01 --end-date 2024-12-31 --apply-scenarios
```

**Generators**: Separate classes for households, businesses, government, and foreign trade in `data_generation/generators/`. Each generator creates entities and daily transactions with realistic patterns.

**Scenarios**: Economic shocks (recession, boom, trade war) are applied via `ScenarioManager`. Scenarios modify transaction multipliers for affected sectors during specific date ranges.

### Running the Dashboard

```bash
streamlit run dashboard/app.py
```

Multi-page Streamlit app. Navigation pages are in `dashboard/pages/`. Components for charts and metrics are in `dashboard/components/`.

### Local Infrastructure (Docker)

```bash
docker-compose up -d
```

Starts:

- **MinIO** (S3-compatible storage): http://localhost:9000
- **Iceberg REST Catalog**: http://localhost:8181
- **PostgreSQL** (alternative to Supabase): localhost:5432
- **Trino** (query engine): http://localhost:8080

## Project-Specific Conventions

### Configuration Management

- YAML configs in `config/`: `pipeline.yml`, `iceberg.yml`, `supabase.yml`
- Environment variables via `.env` (not in repo)
- Supports `${VAR_NAME:default}` syntax in YAML files
- Config loading uses `pydantic-settings` for validation

### Logging Pattern

Uses `loguru` throughout (not standard Python logging):

```python
from loguru import logger
logger.info("Message")
logger.error("Error", exc_info=True)
```

### Transformer Pattern

All transformers in `etl/transformers/` follow this structure:

- Accept `pd.DataFrame` as input
- Add `ingestion_timestamp` and `source_system` fields
- Deduplicate based on business key
- Return transformed `pd.DataFrame`

Example: `MoneyFlowTransformer.transform(raw_data: pd.DataFrame) -> pd.DataFrame`

### Iceberg DDL Location

Table definitions are in `iceberg/ddl/*.sql`. These are CREATE TABLE statements but are NOT executed automatically. Use `scripts/create_iceberg_tables.py` to initialize tables.

### Data Types

- Amounts: `DECIMAL(18,2)`
- Timestamps: Use aware datetimes (UTC) in Python, `TIMESTAMP` in Iceberg
- Dates: `settlement_date` is `DATE` type (partitioning key)
- Boolean flags: `is_domestic`, `is_active`

## Key Integration Points

### Supabase → ETL

- **Extractor**: `etl/extractors/supabase_extractor.py` uses `supabase-py` client
- **Incremental extraction**: Filters by `created_at > last_checkpoint`
- **Full extraction**: Optional date range filters on `settlement_date`

### ETL → Iceberg

- **Loader**: `etl/loaders/iceberg_loader.py` uses `pyiceberg` SDK
- **Write pattern**: Always `append`, never overwrite
- **Partitioning**: Done at table creation; data is automatically partitioned by `settlement_date`

### Iceberg → Analytics

- **SQL queries**: Pre-written analytical queries in `analytics/queries/*.sql`
- **Economic indicators**: Calculated in `analytics/metrics/economic_indicators.py`
- Examples: Money velocity, capital flows, fiscal balance

## Common Pitfalls

1. **Don't modify Iceberg data**: This is an append-only ledger. If data is wrong, generate a correcting/reversing transaction.

2. **Checkpoint before testing**: When testing incremental ETL, clear checkpoints first: `CheckpointManager().clear_checkpoint("money_flow_events")`

3. **Date vs DateTime**: `settlement_date` is DATE (partitioning), `event_timestamp` is TIMESTAMP (sorting/ordering)

4. **Domestic vs Foreign**: Check `is_domestic` flag. Foreign flows involve `foreign` sector and usually different currencies.

5. **YAML environment variables**: Use `${VAR:default}` syntax, not `$VAR` or `${VAR}`. Loader handles substitution.

## Time-Travel Queries

Iceberg snapshots enable querying data "as of" a specific time. This is central to the project's value proposition.

```python
# Query at specific snapshot
table.scan(snapshot_id=snapshot_id).to_arrow()

# Query as of timestamp
table.scan(as_of_timestamp=datetime(2024, 1, 1)).to_arrow()
```

Dashboard's "Time Travel" page demonstrates comparing economic states before/after policy events.

## Testing Approach

- Validators in `etl/utils/validation.py` check schema, nulls, and data quality
- Use `DataValidator.validate()` before loading to Iceberg
- Scenario testing: Compare metrics before/after applying `EconomicScenario`

## Dependencies to Note

- `pyiceberg>=0.6.0`: Iceberg Python SDK
- `supabase>=2.0.0`: Supabase client
- `pydantic>=2.0`: Config and data validation
- `faker>=20.0`: Synthetic data generation
- `streamlit>=1.28.0`: Dashboard framework
- `loguru>=0.7.0`: Logging (not stdlib logging)

## References

- Architecture details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- Full data model: [docs/DATA_MODEL.md](docs/DATA_MODEL.md)
- Project goals: [README.md](README.md)

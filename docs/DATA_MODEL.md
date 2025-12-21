# Data Model Documentation

## Overview

The data model is designed around a **single source of truth**: money flow. Everything else provides context.

## Core Principle

> **Money flow is the primary fact. Everything else is dimensional context.**

## Entity-Relationship Overview

```
┌─────────────────┐
│  dim_sector     │──────┐
└─────────────────┘      │
                         │
┌─────────────────┐      │      ┌─────────────────────────┐
│  dim_country    │──────┼─────▶│  fact_money_flow        │
└─────────────────┘      │      │  (Central fact table)   │
                         │      └─────────────────────────┘
┌─────────────────┐      │
│  dim_currency   │──────┘
└─────────────────┘

┌─────────────────┐
│ dim_policy_event│──────────────▶
└─────────────────┘
```

## Fact Table: `fact_money_flow`

The immutable ledger of all money movements.

### Grain

One row per money flow event (transaction).

### Key Attributes

| Attribute         | Type          | Description                        |
| ----------------- | ------------- | ---------------------------------- |
| `event_id`        | STRING        | Unique event identifier            |
| `transaction_id`  | STRING        | Business transaction ID            |
| `event_timestamp` | TIMESTAMP     | When the transaction was initiated |
| `settlement_date` | DATE          | When the transaction settled       |
| `amount`          | DECIMAL(18,2) | Transaction amount                 |
| `currency`        | STRING        | Currency code                      |
| `source_*`        | Various       | Source entity details              |
| `target_*`        | Various       | Target entity details              |
| `flow_type`       | STRING        | Type of transaction                |
| `is_domestic`     | BOOLEAN       | Domestic vs foreign                |
| `policy_event_id` | STRING        | Associated policy event            |

### Flow Types

- `wage`: Salary payments
- `consumption`: Consumer spending
- `tax`: Tax payments
- `investment`: Business investments
- `export`: Export receipts
- `import`: Import payments
- `social_transfer`: Government transfers
- `b2b_payment`: Business-to-business

### Partitioning Strategy

**Primary Partition**: `days(settlement_date)`

Why?

- Time-series queries typically filter by date
- Enables efficient time-travel
- Natural partition evolution

**Secondary Sort**: `event_timestamp`

Why?

- Maintains event ordering
- Improves query performance for recent data

## Dimension Tables

### `dim_sector`

Economic sectors classification.

**Type**: SCD Type 2 (Slowly Changing Dimension)

| Attribute          | Type    | Description                                |
| ------------------ | ------- | ------------------------------------------ |
| `sector_id`        | STRING  | Unique identifier                          |
| `sector_code`      | STRING  | Business key                               |
| `sector_name`      | STRING  | Display name                               |
| `sector_type`      | STRING  | household/business/government/bank/foreign |
| `parent_sector_id` | STRING  | Hierarchical parent                        |
| `is_domestic`      | BOOLEAN | Domestic sector flag                       |
| `effective_from`   | DATE    | Valid from date                            |
| `effective_to`     | DATE    | Valid to date (NULL = current)             |
| `is_current`       | BOOLEAN | Current version flag                       |

**Sector Hierarchy Example:**

```
Business
├── Retail
├── Manufacturing
├── Services
│   ├── Technology
│   └── Finance
```

### `dim_country`

Countries involved in foreign trade.

| Attribute       | Type    | Description                   |
| --------------- | ------- | ----------------------------- |
| `country_id`    | STRING  | Unique identifier             |
| `country_code`  | STRING  | ISO 3-letter code             |
| `country_name`  | STRING  | Full name                     |
| `is_domestic`   | BOOLEAN | Is this the domestic country? |
| `region`        | STRING  | Geographic region             |
| `currency_code` | STRING  | Default currency              |

### `dim_policy_event`

Economic policy events and shocks.

| Attribute           | Type          | Description                     |
| ------------------- | ------------- | ------------------------------- |
| `policy_event_id`   | STRING        | Unique identifier               |
| `event_code`        | STRING        | Business key                    |
| `event_name`        | STRING        | Display name                    |
| `event_type`        | STRING        | stimulus/shock/rate_change/etc. |
| `event_date`        | DATE          | When the policy took effect     |
| `impact_multiplier` | DECIMAL(10,4) | Expected economic impact        |
| `description`       | STRING        | Detailed description            |

## Snapshot Tables

Pre-aggregated metrics for executive dashboards.

### `snapshot_economy_daily`

Economy-wide daily metrics.

**Grain**: One row per day.

| Category   | Metrics                                                          |
| ---------- | ---------------------------------------------------------------- |
| Flows      | total_domestic_flow, total_foreign_inflow, total_foreign_outflow |
| By Type    | total_wages, total_consumption, total_taxes, total_investment    |
| Indicators | money_velocity, fiscal_balance, trade_balance                    |
| Counts     | transaction_count, active_households, active_businesses          |

**Partitioning**: `months(snapshot_date)`

### `snapshot_sector_daily`

Sector-level daily metrics.

**Grain**: One row per sector per day.

| Category      | Metrics                                                      |
| ------------- | ------------------------------------------------------------ |
| Flows         | total_inflow, total_outflow, net_flow                        |
| Breakdowns    | inflow_by_type (MAP), outflow_by_type (MAP)                  |
| Activity      | transaction_count, avg_transaction_size, active_entity_count |
| Relationships | top_inflow_sectors (ARRAY), top_outflow_sectors (ARRAY)      |

**Partitioning**: `months(snapshot_date), sector_type`

## Data Lineage

Every Iceberg table tracks:

- `ingestion_timestamp`: When data entered the lakehouse
- `source_system`: Origin system (e.g., "supabase")
- `etl_batch_id`: ETL run identifier

This enables:

- Audit trail
- Data quality investigation
- Reproducibility

## Schema Evolution

Iceberg supports schema evolution without rewriting data:

### Supported Operations

- Add columns
- Drop columns (hidden, not deleted)
- Rename columns
- Reorder columns
- Change column types (compatible types)

### Version Control

- Schema changes are versioned
- Old queries continue to work
- New columns return NULL for old data

## Query Patterns

### Time-Series Analysis

```sql
SELECT settlement_date, SUM(amount) as daily_total
FROM fact_money_flow
WHERE settlement_date BETWEEN '2023-01-01' AND '2023-12-31'
  AND is_domestic = true
GROUP BY settlement_date
ORDER BY settlement_date;
```

### Sector Flow Analysis

```sql
SELECT
    source_sector_name,
    target_sector_name,
    SUM(amount) as total_flow
FROM fact_money_flow
WHERE settlement_date = '2023-06-15'
GROUP BY source_sector_name, target_sector_name
ORDER BY total_flow DESC;
```

### Time Travel

```sql
SELECT * FROM fact_money_flow
FOR SYSTEM_TIME AS OF '2023-06-01 00:00:00';
```

## Data Volume Estimates

### Prototype Scale

- **Daily transactions**: 50K - 100K
- **Annual transactions**: 18M - 36M
- **2-year dataset**: 36M - 72M rows
- **Fact table size**: ~5-10 GB (parquet compressed)

### Growth Projections

- Linear with simulation duration
- Constant daily transaction rate (assuming stable economy)
- Compaction reduces file count over time

## Best Practices

1. **Always filter by settlement_date first** - Leverages partitioning
2. **Use snapshot tables for dashboards** - Pre-aggregated, faster
3. **Leverage time travel for analysis** - Compare economic states
4. **Keep dimensions denormalized in fact** - Avoid joins in hot path
5. **Use appropriate data types** - DECIMAL for money, not FLOAT

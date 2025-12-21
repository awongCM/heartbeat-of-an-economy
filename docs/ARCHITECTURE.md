# Architecture Documentation

## Overview

The **Heartbeat of an Economy** project follows a modern lakehouse architecture that separates operational (transactional) concerns from analytical workloads.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Data Generation Layer                    │
│  (Python generators simulating economic entities)            │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                   Operational Layer (Supabase)               │
│  - Transactional database (PostgreSQL)                       │
│  - Money flow events                                          │
│  - Entity tables (households, businesses, etc.)              │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                        ETL Pipeline                          │
│  - Extraction from Supabase                                   │
│  - Transformation & enrichment                                │
│  - Checkpointing for incremental loads                        │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                  Analytical Layer (Iceberg)                  │
│  - Fact tables (immutable money flow ledger)                 │
│  - Dimension tables (sectors, countries, policies)           │
│  - Snapshot tables (daily aggregations)                      │
│  - Time travel enabled                                        │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                      Query Layer                             │
│  - Trino / DuckDB for SQL queries                            │
│  - Pre-built analytical queries                              │
│  - Economic indicators calculation                           │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                  Visualization Layer                         │
│  - Streamlit dashboard                                        │
│  - Interactive charts and metrics                            │
│  - Time travel interface                                      │
└─────────────────────────────────────────────────────────────┘
```

## Design Decisions

### Why Supabase for Transactional Data?

- Provides a realistic operational database environment
- Enables real-time data generation patterns
- Simulates production-like data ingestion
- Easy to set up and manage

### Why Apache Iceberg for Analytics?

- **Time Travel**: Essential for comparing economic states
- **Schema Evolution**: Supports changing requirements
- **Partition Evolution**: Optimize query performance over time
- **ACID Guarantees**: Ensures data consistency
- **Incremental Processing**: Efficient for time-series data

### Data Flow Strategy

1. **Generate → Operational**: Simulate realistic transaction patterns
2. **Extract → Transform**: Enrich with context, deduplicate
3. **Load → Immutable**: Append-only writes to Iceberg
4. **Query → Analyze**: Time-travel enabled queries
5. **Visualize → Understand**: Interactive exploration

## Key Patterns

### Append-Only Architecture

All writes to Iceberg are append-only. No updates or deletes. This ensures:

- Full audit trail
- Time-travel capabilities
- Simplified reasoning about data

### Incremental Processing

ETL uses checkpointing to process only new records:

- Reduces processing time
- Enables near-real-time updates
- Maintains consistency

### Dimensional Modeling

Classic Kimball approach with facts and dimensions:

- `fact_money_flow`: Central fact table
- `dim_*`: Slowly changing dimensions
- `snapshot_*`: Pre-aggregated metrics

## Technology Stack

| Layer            | Technology                      |
| ---------------- | ------------------------------- |
| Transactional DB | Supabase (PostgreSQL)           |
| Data Lakehouse   | Apache Iceberg                  |
| Object Storage   | MinIO (local) / S3 (production) |
| Catalog          | REST Catalog                    |
| Query Engine     | Trino / DuckDB                  |
| ETL Runtime      | Python 3.11+                    |
| Visualization    | Streamlit                       |
| Orchestration    | Manual / Airflow (future)       |

## Scalability Considerations

### Current Scale (Prototype)

- 10K households
- 1K businesses
- 2 years of daily transactions
- ~500K-1M transaction records

### Future Scale

- Horizontal scaling via partitioning
- Distributed query with Trino
- Optimized compaction strategies
- Materialized aggregations

## Security & Access

### Data Classification

- All data is synthetic
- No PII or sensitive information
- Safe for public demonstration

### Access Patterns

- Read-heavy analytical workloads
- Write-once transactional data
- No user-facing updates to Iceberg

## Monitoring & Observability

### ETL Metrics

- Records processed per batch
- Processing duration
- Error rates
- Checkpoint timestamps

### Query Performance

- Query latency
- Snapshot reads
- Partition pruning effectiveness

## Future Enhancements

1. **Real-time Streaming**: Kafka → Iceberg
2. **Advanced Analytics**: ML models on money flows
3. **Orchestration**: Airflow/Prefect for scheduling
4. **Multi-tenancy**: Support multiple fictitious countries
5. **Audit Trail**: Track all data lineage

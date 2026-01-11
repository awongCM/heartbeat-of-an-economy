# Spark Integration Guide

## Overview

The Heartbeat of an Economy ETL pipeline now supports **dual execution modes**:

- **Pandas mode** (default): For incremental loads and small-to-medium datasets (<10M records)
- **Spark mode**: For large-scale reprocessing, historical backfills, and datasets >10M records

Both modes use the same append-only Iceberg architecture and maintain full compatibility.

## When to Use Spark

### Use Spark for:

- **Historical reprocessing**: Multi-year backfills (e.g., reprocessing 2020-2024 data)
- **Large-scale batch loads**: >10 million records
- **Initial data migration**: Migrating existing datasets to Iceberg
- **Heavy transformations**: Complex aggregations across large partitions
- **Parallel processing**: Taking advantage of distributed computing

### Stick with Pandas for:

- **Incremental daily runs**: Processing new transactions (default behavior)
- **Small datasets**: <1 million records
- **Development/testing**: Faster iteration cycles
- **Simple deployments**: No cluster management overhead

## Installation

### Basic Installation (Pandas only)

```bash
pip install -e .
```

### With Spark Support

```bash
pip install -e ".[spark]"
```

This installs PySpark 4.1+ with dependencies.

### Required JARs (Auto-Downloaded)

The Spark session automatically downloads required JARs on first run:

- **PostgreSQL JDBC Driver** (`org.postgresql:postgresql:42.7.3`) - For database connectivity
- **Iceberg Spark Runtime** (`org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.5.0`) - For Iceberg integration

No manual JAR management needed - Spark handles this via Maven.

## Usage Examples

### 1. Incremental Processing (Default - Pandas)

```bash
# Run incremental load with pandas (default)
python -m etl.run_pipeline

# Explicit pandas mode
python -m etl.run_pipeline incremental --execution-mode pandas
```

### 2. Full Load with Spark

```bash
# Full load using Spark
python -m etl.run_pipeline full --execution-mode spark --start-date 2024-01-01 --end-date 2024-12-31
```

### 3. Historical Reprocessing (Recommended for Large Backfills)

```bash
# Reprocess multiple years in 30-day batches
python -m scripts.run_large_scale_reprocessing \
  --start-date 2020-01-01 \
  --end-date 2024-12-31 \
  --batch-size-days 30

# Or use the pipeline directly
python -m etl.run_pipeline reprocess \
  --start-date 2020-01-01 \
  --end-date 2024-12-31 \
  --batch-size-days 60
```

### 4. Incremental with Spark (Large Backlog)

```bash
# If incremental backlog is large (>1M records), use Spark
python -m etl.run_pipeline incremental --execution-mode spark
```

## Architecture

### Dual-Path Design

```
┌─────────────────────────────────────────────────────────┐
│                     ETL Pipeline                         │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────┐          ┌──────────────┐            │
│  │ Pandas Mode  │          │  Spark Mode  │            │
│  └──────┬───────┘          └──────┬───────┘            │
│         │                         │                     │
│    ┌────▼────┐              ┌────▼────┐                │
│    │ Pandas  │              │  Spark  │                │
│    │Extract  │              │ Extract │                │
│    └────┬────┘              └────┬────┘                │
│         │                         │                     │
│    ┌────▼────┐              ┌────▼────┐                │
│    │ Pandas  │              │  Spark  │                │
│    │Transform│              │Transform│                │
│    └────┬────┘              └────┬────┘                │
│         │                         │                     │
│         └───────┬──────────┬──────┘                    │
│                 ▼          ▼                            │
│         ┌──────────────────────┐                       │
│         │   Iceberg Tables     │                       │
│         │  (Append-Only)       │                       │
│         └──────────────────────┘                       │
└─────────────────────────────────────────────────────────┘
```

### Components

#### Pandas Path

- `SupabaseExtractor`: Extracts via `supabase-py` client
- `MoneyFlowTransformer`: Transforms using pandas DataFrames
- `IcebergLoader`: Loads via `pyiceberg` SDK

#### Spark Path

- `SparkSupabaseExtractor`: Extracts via Spark JDBC (parallel reads)
- `SparkMoneyFlowTransformer`: Transforms using PySpark DataFrames
- `SparkIcebergLoader`: Loads via Spark Iceberg connector
- `SparkSessionFactory`: Manages Spark session with Iceberg/S3 config

### Shared Components

- `CheckpointManager`: Tracks last successful run (both modes)
- Iceberg tables: Same schema, partitioning, and time-travel
- Configuration: `pipeline.yml` supports both modes

## Configuration

### Environment Variables

```bash
# Spark Configuration
SPARK_ENABLED=true
SPARK_EXECUTOR_MEMORY=4g
SPARK_DRIVER_MEMORY=2g
SPARK_EXECUTOR_CORES=2
SPARK_NUM_PARTITIONS=10

# Database (required for Spark JDBC)
SUPABASE_DB_HOST=db.xxxxxxxxxxxx.supabase.co
SUPABASE_DB_PORT=5432
SUPABASE_DB_NAME=postgres
SUPABASE_DB_USER=postgres
SUPABASE_DB_PASSWORD=your_password

# Iceberg & S3 (shared)
ICEBERG_CATALOG_URI=http://localhost:8181
ICEBERG_WAREHOUSE=s3://warehouse/heartbeat
MINIO_ENDPOINT=http://localhost:9000
AWS_ACCESS_KEY_ID=minioadmin
AWS_SECRET_ACCESS_KEY=minioadmin
AWS_REGION=us-east-1
```

### pipeline.yml

```yaml
pipeline:
  execution:
    default_mode: pandas
    auto_switch_threshold: 1000000 # Auto-switch to Spark if >1M records

  spark:
    enabled: true
    app_name: heartbeat_economy_etl
    executor_memory: 4g
    driver_memory: 2g
    executor_cores: 2
    num_partitions: 10
    adaptive_execution: true
    reprocess_batch_size_days: 30
    optimize_after_load: true
```

## Performance Tuning

### Spark Configuration

**For Small Clusters (Local/Development)**

```bash
SPARK_EXECUTOR_MEMORY=4g
SPARK_DRIVER_MEMORY=2g
SPARK_EXECUTOR_CORES=2
```

**For Large Clusters (Production)**

```bash
SPARK_EXECUTOR_MEMORY=16g
SPARK_DRIVER_MEMORY=8g
SPARK_EXECUTOR_CORES=4
SPARK_NUM_PARTITIONS=50
```

### Batch Size Tuning

- **Small datasets (<1GB/month)**: 30-60 day batches
- **Medium datasets (1-10GB/month)**: 15-30 day batches
- **Large datasets (>10GB/month)**: 7-15 day batches

### Iceberg Optimization

After large loads, optimize tables:

```python
from etl.loaders.spark_iceberg_loader import SparkIcebergLoader
from etl.utils.spark_session import SparkSessionFactory

spark = SparkSessionFactory.get_or_create()
loader = SparkIcebergLoader(spark)

# Compact small files
loader.optimize_table("fact_money_flow")

# Expire old snapshots (keep last 5)
loader.expire_snapshots("fact_money_flow", older_than_days=7)
```

## Monitoring

### Spark UI

Access Spark UI during job execution: http://localhost:4040

Shows:

- Stage progress
- Task distribution
- Data shuffle metrics
- SQL execution plans

### Logs

```bash
# Tail pipeline logs
tail -f logs/etl_errors.log

# View Spark driver logs
# Logs are output to stdout with loguru formatting
```

### Metrics

Get table statistics after load:

```python
stats = loader.get_table_stats("fact_money_flow")
print(f"Record count: {stats['record_count']}")
print(f"Latest snapshot: {stats['latest_snapshot']}")
```

## Troubleshooting

### Issue: "Spark dependencies not found"

**Solution**: Install Spark extras

```bash
pip install -e ".[spark]"
```

### Issue: "JDBC connection failed"

**Solution**: Check database credentials and network access

```bash
# Test connection
psql "postgresql://$SUPABASE_DB_USER@$SUPABASE_DB_HOST:$SUPABASE_DB_PORT/$SUPABASE_DB_NAME"
```

### Issue: "OutOfMemoryError" in Spark

**Solutions**:

1. Increase executor memory: `SPARK_EXECUTOR_MEMORY=8g`
2. Reduce batch size: `--batch-size-days 15`
3. Increase partitions: `SPARK_NUM_PARTITIONS=20`

### Issue: "S3 endpoint unreachable"

**Solution**: Verify MinIO/S3 configuration

```bash
# Test S3 access
aws s3 ls s3://warehouse/heartbeat --endpoint-url http://localhost:9000
```

### Issue: Slow Spark JDBC reads

**Solution**: Tune JDBC partitioning

- Adjust `lowerBound` and `upperBound` in extractor
- Increase `numPartitions` for more parallel reads
- Use `fetchsize` property to control batch size

## Migration Guide

### Migrating from Pandas-Only to Spark-Enabled

1. **Install Spark dependencies**:

   ```bash
   pip install -e ".[spark]"
   ```

2. **Update environment variables** (add DB credentials for JDBC)

3. **Test with small date range**:

   ```bash
   python -m etl.run_pipeline full \
     --execution-mode spark \
     --start-date 2024-01-01 \
     --end-date 2024-01-31
   ```

4. **Run full historical reprocessing**:

   ```bash
   python -m scripts.run_large_scale_reprocessing \
     --start-date 2020-01-01 \
     --end-date 2024-12-31 \
     --batch-size-days 30
   ```

5. **Verify data integrity**: Use time-travel queries to compare snapshots

### Rollback Plan

Spark mode is **additive only** - it doesn't break pandas mode. If issues arise:

1. Continue using pandas for incremental loads:

   ```bash
   python -m etl.run_pipeline  # Defaults to pandas
   ```

2. Uninstall Spark if needed:
   ```bash
   pip uninstall pyspark
   ```

The pipeline will gracefully fallback to pandas mode.

## Best Practices

1. **Use pandas for daily incrementals**: It's faster for small batches
2. **Use Spark for backfills**: Let it handle parallelization
3. **Batch appropriately**: 30-day batches work well for most cases
4. **Optimize after large loads**: Run table optimization to compact files
5. **Monitor Spark UI**: Watch for data skew or slow stages
6. **Set checkpoints**: Clear checkpoints before manual reprocessing
7. **Test with dry-run**: Use `--dry-run` flag to validate configuration

## Examples

### Example 1: Initial Data Load (1 year)

```bash
# Load 2024 data using Spark
python -m etl.run_pipeline full \
  --execution-mode spark \
  --start-date 2024-01-01 \
  --end-date 2024-12-31
```

### Example 2: Multi-Year Backfill

```bash
# Reprocess 5 years in 30-day batches
python -m scripts.run_large_scale_reprocessing \
  --start-date 2020-01-01 \
  --end-date 2024-12-31 \
  --batch-size-days 30
```

### Example 3: Daily Incremental (Pandas)

```bash
# Daily cron job - uses pandas by default
0 2 * * * cd /path/to/project && python -m etl.run_pipeline incremental
```

### Example 4: Catch-up After Downtime (Spark)

```bash
# If 3 months behind, use Spark for catch-up
python -m etl.run_pipeline incremental --execution-mode spark
```

## References

- Main pipeline: [etl/run_pipeline.py](../etl/run_pipeline.py)
- Spark components: [etl/transformers/spark_money_flow_transformer.py](../etl/transformers/spark_money_flow_transformer.py)
- Configuration: [config/pipeline.yml](../config/pipeline.yml)
- Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)

# ETL Quick Reference: Pandas vs Spark

## When to Use Each Mode

| Scenario                                 | Mode   | Command                                                                                        |
| ---------------------------------------- | ------ | ---------------------------------------------------------------------------------------------- |
| Daily incremental load                   | Pandas | `python -m etl.run_pipeline`                                                                   |
| Initial setup (first load)               | Pandas | `python -m etl.run_pipeline full`                                                              |
| Large historical backfill (>10M records) | Spark  | `python -m scripts.run_large_scale_reprocessing --start-date YYYY-MM-DD --end-date YYYY-MM-DD` |
| Catch-up after downtime (large backlog)  | Spark  | `python -m etl.run_pipeline incremental --execution-mode spark`                                |
| Multi-year reprocessing                  | Spark  | `python -m etl.run_pipeline reprocess --start-date YYYY-MM-DD --end-date YYYY-MM-DD`           |

## Installation

```bash
# Pandas only (default)
pip install -e .

# With Spark support
pip install -e ".[spark]"
```

## Common Commands

### Pandas Mode (Default)

```bash
# Incremental load (daily cron job)
python -m etl.run_pipeline

# Full load with date range
python -m etl.run_pipeline full --start-date 2024-01-01 --end-date 2024-12-31

# Full load (all data)
python -m etl.run_pipeline full
```

### Spark Mode (Large Scale)

```bash
# Historical reprocessing in batches
python -m scripts.run_large_scale_reprocessing \
  --start-date 2020-01-01 \
  --end-date 2024-12-31 \
  --batch-size-days 30

# Full load with Spark
python -m etl.run_pipeline full \
  --execution-mode spark \
  --start-date 2024-01-01 \
  --end-date 2024-12-31

# Incremental with Spark (for large backlogs)
python -m etl.run_pipeline incremental --execution-mode spark

# Direct reprocess command
python -m etl.run_pipeline reprocess \
  --start-date 2020-01-01 \
  --end-date 2024-12-31 \
  --batch-size-days 60
```

## Environment Variables

### Required for Both Modes

```bash
ICEBERG_CATALOG_URI=http://localhost:8181
ICEBERG_WAREHOUSE=s3://warehouse/heartbeat
MINIO_ENDPOINT=http://localhost:9000
AWS_ACCESS_KEY_ID=minioadmin
AWS_SECRET_ACCESS_KEY=minioadmin
```

### Additional for Spark Mode

```bash
SPARK_ENABLED=true
SPARK_EXECUTOR_MEMORY=4g
SPARK_DRIVER_MEMORY=2g
SPARK_EXECUTOR_CORES=2

# Database credentials (for JDBC)
SUPABASE_DB_HOST=db.xxxxxxxxxxxx.supabase.co
SUPABASE_DB_PORT=5432
SUPABASE_DB_NAME=postgres
SUPABASE_DB_USER=postgres
SUPABASE_DB_PASSWORD=your_password
```

## Checkpoint Management

```bash
# View current checkpoint
cat checkpoints/money_flow_events.json

# Clear checkpoint (force reprocess all data)
rm checkpoints/money_flow_events.json

# Checkpoint file format
{
  "last_checkpoint": "2024-01-15T10:30:00.000000",
  "records_processed": 1500000
}
```

## Troubleshooting

### Pandas Mode Issues

**Issue**: Out of memory

```bash
# Solution: Use Spark mode for large datasets
python -m etl.run_pipeline full --execution-mode spark
```

**Issue**: Slow transformation

```bash
# Solution: Reduce batch size or use Spark
# Edit config/pipeline.yml
extraction:
  batch_size: 5000  # Reduce from 10000
```

### Spark Mode Issues

**Issue**: "Spark dependencies not found"

```bash
# Solution: Install Spark extras
pip install -e ".[spark]"
```

**Issue**: "JDBC connection failed"

```bash
# Solution: Check database credentials
psql "postgresql://$SUPABASE_DB_USER@$SUPABASE_DB_HOST:$SUPABASE_DB_PORT/$SUPABASE_DB_NAME"
```

**Issue**: OutOfMemoryError

```bash
# Solution: Increase executor memory
export SPARK_EXECUTOR_MEMORY=8g
export SPARK_DRIVER_MEMORY=4g
```

**Issue**: Slow JDBC reads

```bash
# Solution: Increase parallelism
export SPARK_NUM_PARTITIONS=20
```

## Performance Tuning

### Pandas Mode

- Good for: <10M records
- Memory: ~2-4GB
- Time: 1M records ≈ 2-5 minutes

### Spark Mode

- Good for: >10M records
- Memory: Configurable (4-16GB per executor)
- Time: 100M records ≈ 10-20 minutes (with 10 executors)

### Batch Size Guidelines

| Dataset Size | Batch Size (Days) |
| ------------ | ----------------- |
| <1GB/month   | 60 days           |
| 1-10GB/month | 30 days           |
| >10GB/month  | 15 days           |

## Monitoring

### Pandas Mode

```bash
# Watch logs
tail -f logs/etl_errors.log

# Check progress (if using tqdm)
# Progress bar shown in terminal
```

### Spark Mode

```bash
# Access Spark UI
open http://localhost:4040

# View logs
# Logs output to stdout via loguru

# Check table stats
python -c "
from etl.utils.spark_session import SparkSessionFactory
from etl.loaders.spark_iceberg_loader import SparkIcebergLoader
spark = SparkSessionFactory.get_or_create()
loader = SparkIcebergLoader(spark)
stats = loader.get_table_stats('fact_money_flow')
print(stats)
"
```

## Best Practices

1. **Use pandas for daily operations** - It's faster for incremental loads
2. **Use Spark for backfills** - Let it handle parallelization
3. **Batch appropriately** - 30-day batches work well for most cases
4. **Clear checkpoints carefully** - Only when intentionally reprocessing
5. **Monitor Spark UI** - Watch for data skew and slow stages
6. **Optimize after large loads** - Run table maintenance
7. **Test with small date ranges** - Before running full reprocessing

## Quick Decision Tree

```
Need to process data?
│
├─ Is it <10M records?
│  └─ Use pandas mode ✓
│
├─ Is it >10M records or multi-year backfill?
│  └─ Use Spark mode ✓
│
├─ Is it daily/hourly incremental?
│  └─ Use pandas mode ✓
│
└─ Unsure?
   └─ Start with pandas, switch to Spark if slow ✓
```

## See Also

- [Full Spark Integration Guide](SPARK_INTEGRATION.md)
- [Architecture Documentation](ARCHITECTURE.md)
- [Data Model](DATA_MODEL.md)

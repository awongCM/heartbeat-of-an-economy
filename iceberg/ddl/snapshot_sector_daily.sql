-- Iceberg Table: snapshot_sector_daily
-- Description: Daily snapshot of sector-level metrics

CREATE TABLE IF NOT EXISTS heartbeat_economy.snapshot_sector_daily (
    snapshot_date DATE NOT NULL,
    sector_code STRING NOT NULL,
    sector_name STRING NOT NULL,
    sector_type STRING NOT NULL,
    
    -- Inflows and outflows
    total_inflow DECIMAL(20, 2),
    total_outflow DECIMAL(20, 2),
    net_flow DECIMAL(20, 2),
    
    -- By flow type
    inflow_by_type MAP<STRING, DECIMAL(20, 2)>,
    outflow_by_type MAP<STRING, DECIMAL(20, 2)>,
    
    -- Transaction metrics
    transaction_count BIGINT,
    avg_transaction_size DECIMAL(18, 2),
    
    -- Active entities in sector
    active_entity_count BIGINT,
    
    -- Cross-sector flows (top 5 counterparties)
    top_inflow_sectors ARRAY<STRUCT<sector_code: STRING, amount: DECIMAL(20, 2)>>,
    top_outflow_sectors ARRAY<STRUCT<sector_code: STRING, amount: DECIMAL(20, 2)>>,
    
    -- Snapshot metadata
    snapshot_timestamp TIMESTAMP NOT NULL,
    source_snapshot_id BIGINT,
    
    -- Lineage
    etl_batch_id STRING,
    created_at TIMESTAMP
)
USING iceberg
PARTITIONED BY (months(snapshot_date), sector_type)
TBLPROPERTIES (
    'write.format.default' = 'parquet',
    'format-version' = '2'
);

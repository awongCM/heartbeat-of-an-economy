-- Iceberg Table: snapshot_economy_daily
-- Description: Daily snapshot of economy-wide metrics

CREATE TABLE IF NOT EXISTS heartbeat_economy.snapshot_economy_daily (
    snapshot_date DATE NOT NULL,
    
    -- Total flows
    total_domestic_flow DECIMAL(20, 2),
    total_foreign_inflow DECIMAL(20, 2),
    total_foreign_outflow DECIMAL(20, 2),
    net_foreign_flow DECIMAL(20, 2),
    
    -- By flow type
    total_wages DECIMAL(20, 2),
    total_consumption DECIMAL(20, 2),
    total_investment DECIMAL(20, 2),
    total_government_spending DECIMAL(20, 2),
    total_taxes DECIMAL(20, 2),
    total_exports DECIMAL(20, 2),
    total_imports DECIMAL(20, 2),
    
    -- Economic indicators
    money_velocity DECIMAL(10, 4),
    fiscal_balance DECIMAL(20, 2),
    trade_balance DECIMAL(20, 2),
    
    -- Transaction counts
    transaction_count BIGINT,
    domestic_transaction_count BIGINT,
    foreign_transaction_count BIGINT,
    
    -- Active entities
    active_households BIGINT,
    active_businesses BIGINT,
    
    -- Policy context
    active_policy_events ARRAY<STRING>,
    
    -- Snapshot metadata
    snapshot_timestamp TIMESTAMP NOT NULL,
    source_snapshot_id BIGINT,
    
    -- Lineage
    etl_batch_id STRING,
    created_at TIMESTAMP
)
USING iceberg
PARTITIONED BY (months(snapshot_date))
TBLPROPERTIES (
    'write.format.default' = 'parquet',
    'format-version' = '2'
);

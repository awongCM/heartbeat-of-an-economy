-- Iceberg Table: dim_policy_event
-- Description: Dimension table for policy events and economic shocks

CREATE TABLE IF NOT EXISTS heartbeat_economy.dim_policy_event (
    policy_event_id STRING NOT NULL,
    event_code STRING NOT NULL,
    event_name STRING NOT NULL,
    event_type STRING NOT NULL,  -- stimulus, rate_change, shock, recovery, baseline
    event_date DATE NOT NULL,
    description STRING,
    impact_multiplier DECIMAL(10, 4),
    
    -- Additional context
    affected_sectors ARRAY<STRING>,
    duration_days INT,
    
    -- Lineage
    created_at TIMESTAMP
)
USING iceberg
TBLPROPERTIES (
    'write.format.default' = 'parquet',
    'format-version' = '2'
);

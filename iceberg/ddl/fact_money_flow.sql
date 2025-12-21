-- Iceberg Table: fact_money_flow
-- Description: Core fact table capturing all money movements in the economy

CREATE TABLE IF NOT EXISTS heartbeat_economy.fact_money_flow (
    -- Primary identifiers
    event_id STRING NOT NULL,
    transaction_id STRING NOT NULL,
    
    -- Temporal attributes
    event_timestamp TIMESTAMP NOT NULL,
    settlement_date DATE NOT NULL,
    ingestion_timestamp TIMESTAMP NOT NULL,
    
    -- Money flow attributes
    amount DECIMAL(18, 2) NOT NULL,
    currency STRING NOT NULL,
    
    -- Source attributes
    source_entity_id STRING,
    source_entity_type STRING NOT NULL,
    source_sector_id STRING,
    source_sector_code STRING,
    source_sector_name STRING,
    source_sector_type STRING,
    
    -- Target attributes
    target_entity_id STRING,
    target_entity_type STRING NOT NULL,
    target_sector_id STRING,
    target_sector_code STRING,
    target_sector_name STRING,
    target_sector_type STRING,
    
    -- Classification
    flow_type STRING NOT NULL,
    payment_channel STRING,
    is_domestic BOOLEAN NOT NULL,
    
    -- Geographic
    source_country_code STRING,
    target_country_code STRING,
    
    -- Policy context
    policy_event_id STRING,
    policy_event_code STRING,
    policy_event_name STRING,
    
    -- Status and metadata
    status STRING,
    description STRING,
    metadata STRING,  -- JSON stored as string
    
    -- Lineage
    source_system STRING,
    etl_batch_id STRING,
    etl_timestamp TIMESTAMP
)
USING iceberg
PARTITIONED BY (days(settlement_date))
TBLPROPERTIES (
    'write.format.default' = 'parquet',
    'write.parquet.compression-codec' = 'snappy',
    'write.metadata.compression-codec' = 'gzip',
    'format-version' = '2',
    'write.distribution-mode' = 'hash',
    'commit.retry.num-retries' = '3'
);

-- Create indexes for query optimization
CREATE INDEX IF NOT EXISTS idx_money_flow_settlement 
ON heartbeat_economy.fact_money_flow (settlement_date);

CREATE INDEX IF NOT EXISTS idx_money_flow_source_sector 
ON heartbeat_economy.fact_money_flow (source_sector_code);

CREATE INDEX IF NOT EXISTS idx_money_flow_target_sector 
ON heartbeat_economy.fact_money_flow (target_sector_code);

CREATE INDEX IF NOT EXISTS idx_money_flow_flow_type 
ON heartbeat_economy.fact_money_flow (flow_type);

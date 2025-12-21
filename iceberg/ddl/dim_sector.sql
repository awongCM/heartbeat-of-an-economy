-- Iceberg Table: dim_sector
-- Description: Dimension table for economic sectors

CREATE TABLE IF NOT EXISTS heartbeat_economy.dim_sector (
    sector_id STRING NOT NULL,
    sector_code STRING NOT NULL,
    sector_name STRING NOT NULL,
    sector_type STRING NOT NULL,  -- household, business, government, bank, foreign
    parent_sector_id STRING,
    parent_sector_code STRING,
    is_domestic BOOLEAN,
    description STRING,
    
    -- SCD Type 2 attributes
    effective_from DATE NOT NULL,
    effective_to DATE,
    is_current BOOLEAN NOT NULL,
    
    -- Lineage
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)
USING iceberg
TBLPROPERTIES (
    'write.format.default' = 'parquet',
    'format-version' = '2'
);

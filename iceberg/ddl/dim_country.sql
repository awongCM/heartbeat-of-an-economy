-- Iceberg Table: dim_country
-- Description: Dimension table for countries

CREATE TABLE IF NOT EXISTS heartbeat_economy.dim_country (
    country_id STRING NOT NULL,
    country_code STRING NOT NULL,
    country_name STRING NOT NULL,
    is_domestic BOOLEAN NOT NULL,
    region STRING,
    currency_code STRING,
    
    -- SCD Type 2 attributes
    effective_from DATE NOT NULL,
    effective_to DATE,
    is_current BOOLEAN NOT NULL,
    
    -- Lineage
    created_at TIMESTAMP
)
USING iceberg
TBLPROPERTIES (
    'write.format.default' = 'parquet',
    'format-version' = '2'
);

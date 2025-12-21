-- Iceberg Table: dim_currency
-- Description: Dimension table for currencies

CREATE TABLE IF NOT EXISTS heartbeat_economy.dim_currency (
    currency_code STRING NOT NULL,
    currency_name STRING NOT NULL,
    symbol STRING,
    is_domestic BOOLEAN NOT NULL,
    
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

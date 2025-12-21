-- Sector Analysis
-- Analyzes money flow patterns by economic sector

WITH sector_daily AS (
    SELECT 
        settlement_date,
        source_sector_code,
        source_sector_name,
        source_sector_type,
        target_sector_code,
        target_sector_name,
        target_sector_type,
        flow_type,
        SUM(amount) AS total_amount,
        COUNT(*) AS transaction_count
    FROM heartbeat_economy.fact_money_flow
    WHERE settlement_date >= DATE '2023-01-01'
        AND is_domestic = true
    GROUP BY 
        settlement_date,
        source_sector_code,
        source_sector_name,
        source_sector_type,
        target_sector_code,
        target_sector_name,
        target_sector_type,
        flow_type
),
sector_totals AS (
    SELECT 
        settlement_date,
        source_sector_code AS sector_code,
        source_sector_name AS sector_name,
        source_sector_type AS sector_type,
        SUM(total_amount) AS outflow,
        0 AS inflow
    FROM sector_daily
    GROUP BY settlement_date, source_sector_code, source_sector_name, source_sector_type
    
    UNION ALL
    
    SELECT 
        settlement_date,
        target_sector_code AS sector_code,
        target_sector_name AS sector_name,
        target_sector_type AS sector_type,
        0 AS outflow,
        SUM(total_amount) AS inflow
    FROM sector_daily
    GROUP BY settlement_date, target_sector_code, target_sector_name, target_sector_type
),
sector_net AS (
    SELECT 
        settlement_date,
        sector_code,
        sector_name,
        sector_type,
        SUM(inflow) AS total_inflow,
        SUM(outflow) AS total_outflow,
        SUM(inflow) - SUM(outflow) AS net_flow
    FROM sector_totals
    GROUP BY settlement_date, sector_code, sector_name, sector_type
)
SELECT 
    settlement_date,
    sector_code,
    sector_name,
    sector_type,
    total_inflow,
    total_outflow,
    net_flow,
    -- Rolling 7-day averages
    AVG(total_inflow) OVER (
        PARTITION BY sector_code 
        ORDER BY settlement_date 
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS avg_inflow_7d,
    AVG(total_outflow) OVER (
        PARTITION BY sector_code 
        ORDER BY settlement_date 
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS avg_outflow_7d,
    AVG(net_flow) OVER (
        PARTITION BY sector_code 
        ORDER BY settlement_date 
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS avg_net_flow_7d
FROM sector_net
ORDER BY settlement_date, sector_type, sector_code;

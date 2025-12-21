-- Money Velocity Analysis
-- Calculates the velocity of money in the economy

WITH daily_totals AS (
    SELECT 
        settlement_date,
        SUM(CASE WHEN is_domestic THEN amount ELSE 0 END) AS domestic_flow,
        COUNT(DISTINCT CASE WHEN is_domestic THEN transaction_id END) AS transaction_count
    FROM heartbeat_economy.fact_money_flow
    WHERE settlement_date >= DATE '2023-01-01'
    GROUP BY settlement_date
),
velocity_metrics AS (
    SELECT 
        settlement_date,
        domestic_flow,
        transaction_count,
        -- Rolling 30-day average daily flow
        AVG(domestic_flow) OVER (
            ORDER BY settlement_date 
            ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
        ) AS avg_daily_flow_30d,
        -- Rolling 30-day total flow
        SUM(domestic_flow) OVER (
            ORDER BY settlement_date 
            ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
        ) AS total_flow_30d
    FROM daily_totals
)
SELECT 
    settlement_date,
    domestic_flow,
    transaction_count,
    avg_daily_flow_30d,
    total_flow_30d,
    -- Velocity approximation: turnover rate
    CASE 
        WHEN avg_daily_flow_30d > 0 
        THEN domestic_flow / avg_daily_flow_30d 
        ELSE 0 
    END AS velocity_index,
    -- Transactions per million in flow
    CASE 
        WHEN domestic_flow > 0 
        THEN transaction_count / (domestic_flow / 1000000.0)
        ELSE 0 
    END AS transactions_per_million
FROM velocity_metrics
WHERE settlement_date >= DATE '2023-02-01'  -- After warm-up period
ORDER BY settlement_date;

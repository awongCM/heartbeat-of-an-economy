-- Capital Flows Analysis
-- Analyzes net capital inflows and outflows over time

WITH daily_foreign_flows AS (
    SELECT 
        settlement_date,
        SUM(CASE 
            WHEN NOT is_domestic AND target_country_code = 'FIC' 
            THEN amount 
            ELSE 0 
        END) AS foreign_inflow,
        SUM(CASE 
            WHEN NOT is_domestic AND source_country_code = 'FIC' 
            THEN amount 
            ELSE 0 
        END) AS foreign_outflow
    FROM heartbeat_economy.fact_money_flow
    WHERE settlement_date >= DATE '2023-01-01'
    GROUP BY settlement_date
),
flow_metrics AS (
    SELECT 
        settlement_date,
        foreign_inflow,
        foreign_outflow,
        foreign_inflow - foreign_outflow AS net_foreign_flow,
        SUM(foreign_inflow - foreign_outflow) OVER (
            ORDER BY settlement_date 
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_net_flow
    FROM daily_foreign_flows
)
SELECT 
    settlement_date,
    foreign_inflow,
    foreign_outflow,
    net_foreign_flow,
    cumulative_net_flow,
    -- 7-day moving average
    AVG(net_foreign_flow) OVER (
        ORDER BY settlement_date 
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS net_flow_7d_avg,
    -- Month-over-month change
    LAG(net_foreign_flow, 30) OVER (ORDER BY settlement_date) AS net_flow_30d_ago
FROM flow_metrics
ORDER BY settlement_date;

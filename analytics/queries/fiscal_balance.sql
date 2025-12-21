-- Fiscal Balance Analysis
-- Analyzes government revenue vs expenditure

WITH government_flows AS (
    SELECT 
        settlement_date,
        flow_type,
        SUM(CASE 
            WHEN target_sector_type = 'government' THEN amount 
            ELSE 0 
        END) AS revenue,
        SUM(CASE 
            WHEN source_sector_type = 'government' THEN amount 
            ELSE 0 
        END) AS expenditure
    FROM heartbeat_economy.fact_money_flow
    WHERE settlement_date >= DATE '2023-01-01'
        AND (source_sector_type = 'government' OR target_sector_type = 'government')
    GROUP BY settlement_date, flow_type
),
daily_fiscal AS (
    SELECT 
        settlement_date,
        SUM(revenue) AS total_revenue,
        SUM(expenditure) AS total_expenditure,
        SUM(revenue) - SUM(expenditure) AS fiscal_balance
    FROM government_flows
    GROUP BY settlement_date
),
cumulative_fiscal AS (
    SELECT 
        settlement_date,
        total_revenue,
        total_expenditure,
        fiscal_balance,
        SUM(fiscal_balance) OVER (
            ORDER BY settlement_date 
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_balance,
        -- Monthly totals
        SUM(total_revenue) OVER (
            ORDER BY settlement_date 
            ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
        ) AS monthly_revenue,
        SUM(total_expenditure) OVER (
            ORDER BY settlement_date 
            ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
        ) AS monthly_expenditure
    FROM daily_fiscal
)
SELECT 
    settlement_date,
    total_revenue,
    total_expenditure,
    fiscal_balance,
    cumulative_balance,
    monthly_revenue,
    monthly_expenditure,
    monthly_revenue - monthly_expenditure AS monthly_balance,
    CASE 
        WHEN monthly_revenue > 0 
        THEN (monthly_expenditure / monthly_revenue) * 100 
        ELSE 0 
    END AS expenditure_to_revenue_pct
FROM cumulative_fiscal
ORDER BY settlement_date;

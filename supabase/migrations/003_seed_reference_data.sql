-- Migration: 003_seed_reference_data.sql
-- Description: Seed reference data for dimensions

-- Seed domestic country
INSERT INTO dim_countries (country_code, country_name, is_domestic, region, currency_code)
VALUES 
    ('FIC', 'Fictitious Country', true, 'Domestic', 'LOCAL'),
    ('USA', 'United States', false, 'North America', 'USD'),
    ('EUR', 'European Union', false, 'Europe', 'EUR'),
    ('GBR', 'United Kingdom', false, 'Europe', 'GBP');

-- Seed sectors
INSERT INTO dim_sectors (sector_code, sector_name, sector_type, is_domestic, description)
VALUES 
    -- Household sectors
    ('HH_LOW', 'Low Income Households', 'household', true, 'Households in the lower income bracket'),
    ('HH_MID', 'Middle Income Households', 'household', true, 'Households in the middle income bracket'),
    ('HH_HIGH', 'High Income Households', 'household', true, 'Households in the upper income bracket'),
    
    -- Business sectors
    ('BIZ_RETAIL', 'Retail Trade', 'business', true, 'Retail and wholesale trade businesses'),
    ('BIZ_MFG', 'Manufacturing', 'business', true, 'Manufacturing and production'),
    ('BIZ_SERVICES', 'Services', 'business', true, 'Service sector businesses'),
    ('BIZ_TECH', 'Technology', 'business', true, 'Technology and digital services'),
    ('BIZ_FINANCE', 'Financial Services', 'business', true, 'Banking and financial institutions'),
    
    -- Government sectors
    ('GOV_REVENUE', 'Government Revenue', 'government', true, 'Tax collection and revenue'),
    ('GOV_SPENDING', 'Government Spending', 'government', true, 'Government expenditure'),
    ('GOV_TRANSFER', 'Social Transfers', 'government', true, 'Welfare and social programs'),
    
    -- Banking
    ('BANK_DOMESTIC', 'Domestic Banks', 'bank', true, 'Domestic banking sector'),
    
    -- Foreign sectors
    ('FOR_TRADE', 'Foreign Trade', 'foreign', false, 'International trade partners'),
    ('FOR_INVEST', 'Foreign Investment', 'foreign', false, 'Foreign investors'),
    ('FOR_REMIT', 'Remittances', 'foreign', false, 'International remittances');

-- Seed sample policy events
INSERT INTO dim_policy_events (event_code, event_name, event_type, event_date, description, impact_multiplier)
VALUES 
    ('BASELINE', 'Baseline Economy', 'baseline', '2023-01-01', 'Normal economic conditions', 1.0),
    ('STIM_2023Q2', 'Q2 2023 Stimulus Package', 'stimulus', '2023-04-01', 'Government stimulus injection', 1.15),
    ('RATE_HIKE_2023Q3', 'Interest Rate Increase', 'rate_change', '2023-07-01', 'Central bank rate hike', 0.95),
    ('PANDEMIC_SHOCK', 'Pandemic Shock', 'shock', '2024-03-15', 'Economic disruption event', 0.70),
    ('RECOVERY_2024Q3', 'Economic Recovery', 'recovery', '2024-07-01', 'Post-shock recovery phase', 1.10);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger for dim_sectors
CREATE TRIGGER update_dim_sectors_updated_at
    BEFORE UPDATE ON dim_sectors
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

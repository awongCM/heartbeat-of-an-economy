-- Migration: 002_money_flow_tables.sql
-- Description: Create transactional money flow tables

-- Economic entities: Households
CREATE TABLE households (
    household_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    household_code VARCHAR(50) UNIQUE NOT NULL,
    sector_id UUID REFERENCES dim_sectors(sector_id),
    income_bracket VARCHAR(50),
    num_members INTEGER,
    location VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Economic entities: Businesses
CREATE TABLE businesses (
    business_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    business_code VARCHAR(50) UNIQUE NOT NULL,
    business_name VARCHAR(255),
    sector_id UUID REFERENCES dim_sectors(sector_id),
    industry VARCHAR(100),
    size_category VARCHAR(50),  -- small, medium, large
    is_exporter BOOLEAN DEFAULT false,
    is_importer BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Economic entities: Government accounts
CREATE TABLE government_accounts (
    account_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    account_code VARCHAR(50) UNIQUE NOT NULL,
    account_name VARCHAR(255),
    account_type VARCHAR(100),  -- revenue, expenditure, transfer
    ministry VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Economic entities: Foreign entities
CREATE TABLE foreign_entities (
    entity_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    entity_code VARCHAR(50) UNIQUE NOT NULL,
    entity_name VARCHAR(255),
    country_id UUID REFERENCES dim_countries(country_id),
    entity_type VARCHAR(100),  -- trade_partner, investor, remittance
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Core transactional table: Money flow events
CREATE TABLE money_flow_events (
    event_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    transaction_id VARCHAR(100) UNIQUE NOT NULL,
    
    -- Temporal attributes
    event_timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    settlement_date DATE NOT NULL,
    
    -- Money flow attributes
    amount DECIMAL(18, 2) NOT NULL,
    currency currency_code NOT NULL DEFAULT 'LOCAL',
    
    -- Source and target
    source_entity_id UUID,
    source_entity_type VARCHAR(50) NOT NULL,  -- household, business, government, foreign
    source_sector_id UUID REFERENCES dim_sectors(sector_id),
    
    target_entity_id UUID,
    target_entity_type VARCHAR(50) NOT NULL,
    target_sector_id UUID REFERENCES dim_sectors(sector_id),
    
    -- Classification
    flow_type VARCHAR(100) NOT NULL,  -- wage, consumption, tax, investment, export, import, etc.
    payment_channel VARCHAR(50),  -- bank_transfer, cash, card, etc.
    is_domestic BOOLEAN NOT NULL DEFAULT true,
    
    -- Policy and context
    policy_event_id UUID REFERENCES dim_policy_events(policy_event_id),
    
    -- Status
    status transaction_status DEFAULT 'settled',
    
    -- Metadata
    description TEXT,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints
    CONSTRAINT positive_amount CHECK (amount > 0)
);

-- Create indexes for performance
CREATE INDEX idx_money_flow_event_timestamp ON money_flow_events(event_timestamp);
CREATE INDEX idx_money_flow_settlement_date ON money_flow_events(settlement_date);
CREATE INDEX idx_money_flow_source_sector ON money_flow_events(source_sector_id);
CREATE INDEX idx_money_flow_target_sector ON money_flow_events(target_sector_id);
CREATE INDEX idx_money_flow_flow_type ON money_flow_events(flow_type);
CREATE INDEX idx_money_flow_domestic ON money_flow_events(is_domestic);
CREATE INDEX idx_money_flow_policy_event ON money_flow_events(policy_event_id);
CREATE INDEX idx_money_flow_status ON money_flow_events(status);

-- Create composite index for incremental ETL
CREATE INDEX idx_money_flow_etl ON money_flow_events(created_at, status);

-- Entity type indexes
CREATE INDEX idx_households_sector ON households(sector_id);
CREATE INDEX idx_businesses_sector ON businesses(sector_id);
CREATE INDEX idx_foreign_entities_country ON foreign_entities(country_id);

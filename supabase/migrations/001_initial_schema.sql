-- Migration: 001_initial_schema.sql
-- Description: Create initial schema for the Heartbeat of an Economy transactional system

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create enums
CREATE TYPE sector_type AS ENUM (
    'household',
    'business',
    'government',
    'bank',
    'foreign'
);

CREATE TYPE transaction_status AS ENUM (
    'pending',
    'settled',
    'failed',
    'cancelled'
);

CREATE TYPE currency_code AS ENUM (
    'USD',
    'EUR',
    'GBP',
    'LOCAL'  -- Fictitious local currency
);

-- Create sectors dimension table
CREATE TABLE dim_sectors (
    sector_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    sector_code VARCHAR(50) UNIQUE NOT NULL,
    sector_name VARCHAR(255) NOT NULL,
    sector_type sector_type NOT NULL,
    parent_sector_id UUID REFERENCES dim_sectors(sector_id),
    is_domestic BOOLEAN DEFAULT true,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create countries dimension table
CREATE TABLE dim_countries (
    country_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    country_code VARCHAR(3) UNIQUE NOT NULL,
    country_name VARCHAR(255) NOT NULL,
    is_domestic BOOLEAN DEFAULT false,
    region VARCHAR(100),
    currency_code currency_code DEFAULT 'USD',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create policy events dimension table
CREATE TABLE dim_policy_events (
    policy_event_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_code VARCHAR(50) UNIQUE NOT NULL,
    event_name VARCHAR(255) NOT NULL,
    event_type VARCHAR(100) NOT NULL,  -- stimulus, rate_change, shock, etc.
    event_date DATE NOT NULL,
    description TEXT,
    impact_multiplier DECIMAL(10, 4) DEFAULT 1.0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes
CREATE INDEX idx_sectors_type ON dim_sectors(sector_type);
CREATE INDEX idx_sectors_domestic ON dim_sectors(is_domestic);
CREATE INDEX idx_countries_code ON dim_countries(country_code);
CREATE INDEX idx_policy_events_date ON dim_policy_events(event_date);

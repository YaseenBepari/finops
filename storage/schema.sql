CREATE TABLE IF NOT EXISTS ingestion_runs (
    run_id UUID PRIMARY KEY,
    source_name VARCHAR(50) NOT NULL,
    source_type VARCHAR(20) NOT NULL,
    source_reference TEXT NOT NULL,
    provider VARCHAR(20),
    status VARCHAR(30) NOT NULL,
    started_at TIMESTAMPTZ NOT NULL,
    completed_at TIMESTAMPTZ,
    records_received INTEGER NOT NULL DEFAULT 0,
    records_loaded INTEGER NOT NULL DEFAULT 0,
    records_rejected INTEGER NOT NULL DEFAULT 0,
    records_updated INTEGER NOT NULL DEFAULT 0,
    records_skipped_duplicate INTEGER NOT NULL DEFAULT 0,
    error_message TEXT
);

CREATE TABLE IF NOT EXISTS cloud_cost_records (
    cost_record_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id UUID NOT NULL REFERENCES ingestion_runs(run_id),
    source_name VARCHAR(50) NOT NULL,
    provider VARCHAR(20) NOT NULL,
    source_record_reference TEXT NOT NULL,
    account_id TEXT NOT NULL,
    usage_date DATE NOT NULL,
    service_name TEXT NOT NULL,
    cost_amount NUMERIC(18, 6) NOT NULL,
    currency_code CHAR(3) NOT NULL,
    billing_period_start DATE,
    billing_period_end DATE,
    usage_start_time TIMESTAMPTZ,
    usage_end_time TIMESTAMPTZ,
    account_name TEXT,
    service_category TEXT,
    resource_id TEXT,
    resource_name TEXT,
    resource_type TEXT,
    region TEXT,
    availability_zone TEXT,
    usage_type TEXT,
    operation TEXT,
    usage_quantity NUMERIC(24, 8),
    usage_unit TEXT,
    cost_type VARCHAR(30) NOT NULL,
    pricing_model VARCHAR(30) NOT NULL,
    team_name TEXT NOT NULL DEFAULT 'Unallocated',
    application_name TEXT NOT NULL DEFAULT 'Unallocated',
    environment TEXT NOT NULL DEFAULT 'Unknown',
    cost_center TEXT,
    tags JSONB NOT NULL DEFAULT '{}'::jsonb,
    deduplication_key CHAR(64) NOT NULL UNIQUE,
    first_seen_run_id UUID NOT NULL REFERENCES ingestion_runs(run_id),
    last_seen_run_id UUID NOT NULL REFERENCES ingestion_runs(run_id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS rejected_billing_records (
    rejection_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id UUID NOT NULL REFERENCES ingestion_runs(run_id),
    source_name VARCHAR(50) NOT NULL,
    provider VARCHAR(20) NOT NULL,
    source_reference TEXT NOT NULL,
    source_record_reference TEXT NOT NULL,
    raw_payload JSONB NOT NULL,
    errors JSONB NOT NULL,
    rejected_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_cost_records_usage_date ON cloud_cost_records (usage_date);
CREATE INDEX IF NOT EXISTS idx_cost_records_provider_date ON cloud_cost_records (provider, usage_date);
CREATE INDEX IF NOT EXISTS idx_cost_records_team_date ON cloud_cost_records (team_name, usage_date);
CREATE INDEX IF NOT EXISTS idx_cost_records_application_date ON cloud_cost_records (application_name, usage_date);
CREATE INDEX IF NOT EXISTS idx_cost_records_resource ON cloud_cost_records (resource_id);
CREATE INDEX IF NOT EXISTS idx_cost_records_run ON cloud_cost_records (run_id);

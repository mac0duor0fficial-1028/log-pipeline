-- 1. Create a dedicated schema for raw/ingested log data
CREATE SCHEMA IF NOT EXISTS logs;

-- 2. Drop the access_logs table during rebuild
DROP TABLE IF EXISTS logs.access_logs;

-- 3. Create the access_logs table matching the 5 columns in logs/access.log
CREATE TABLE IF NOT EXISTS logs.access_logs (
    id BIGSERIAL PRIMARY KEY,
    event_timestamp TIMESTAMPTZ NOT NULL,
    http_method VARCHAR(10) NOT NULL,
    endpoint VARCHAR(255) NOT NULL,
    status_code SMALLINT NOT NULL,
    response_time_ms INTEGER NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_access_log_event UNIQUE (
        event_timestamp,
        http_method,
        endpoint,
        status_code,
        response_time_ms
    )
);

-- 4. Add indexes for common analytical queries (time-series, errors, slow endpoints)
CREATE INDEX IF NOT EXISTS idx_access_logs_timestamp 
    ON logs.access_logs (event_timestamp DESC);

CREATE INDEX IF NOT EXISTS idx_access_logs_status_code 
    ON logs.access_logs (status_code);

CREATE INDEX IF NOT EXISTS idx_access_logs_endpoint 
    ON logs.access_logs (endpoint);

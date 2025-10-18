-- Temporal Schema without cross-database foreign keys
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

-- Drop tables if they exist
DROP TABLE IF EXISTS raw_ndvi_data CASCADE;
DROP TABLE IF EXISTS raw_weather_data CASCADE;
DROP TABLE IF EXISTS raw_soil_data CASCADE;

CREATE TABLE raw_ndvi_data (
    id UUID DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    ndvi_value FLOAT,
    satellite_source TEXT,
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (id, timestamp)
);

SELECT create_hypertable('raw_ndvi_data', 'timestamp');
CREATE INDEX idx_raw_ndvi_land_time ON raw_ndvi_data (land_id, timestamp);

CREATE TABLE raw_weather_data (
    id UUID DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    temperature FLOAT,
    humidity FLOAT,
    precipitation FLOAT,
    wind_speed FLOAT,
    weather_source TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (id, timestamp)
);

SELECT create_hypertable('raw_weather_data', 'timestamp');
CREATE INDEX idx_raw_weather_land_time ON raw_weather_data (land_id, timestamp);

CREATE TABLE raw_soil_data (
    id UUID DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    ph_level FLOAT,
    moisture_content FLOAT,
    organic_matter FLOAT,
    nitrogen FLOAT,
    phosphorus FLOAT,
    potassium FLOAT,
    soil_source TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (id, timestamp)
);

SELECT create_hypertable('raw_soil_data', 'timestamp');
CREATE INDEX idx_raw_soil_land_time ON raw_soil_data (land_id, timestamp);

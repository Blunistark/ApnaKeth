CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

CREATE TABLE raw_ndvi_data (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    ndvi_value FLOAT,
    latitude FLOAT,
    longitude FLOAT,
    satellite_source VARCHAR,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    FOREIGN KEY (land_id) REFERENCES user_management.land_parcels(land_id),
    UNIQUE (land_id, timestamp)
);

SELECT create_hypertable('raw_ndvi_data', 'timestamp');

CREATE INDEX ON raw_ndvi_data (land_id, timestamp);

CREATE TABLE raw_weather_data (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    temperature FLOAT,
    rainfall FLOAT,
    humidity FLOAT,
    wind_speed FLOAT,
    source VARCHAR,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    FOREIGN KEY (land_id) REFERENCES user_management.land_parcels(land_id),
    UNIQUE (land_id, timestamp)
);

SELECT create_hypertable('raw_weather_data', 'timestamp');

CREATE INDEX ON raw_weather_data (land_id, timestamp);

CREATE TABLE raw_soil_data (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    soil_moisture FLOAT,
    ph_level FLOAT,
    nitrogen FLOAT,
    phosphorus FLOAT,
    potassium FLOAT,
    source VARCHAR,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    FOREIGN KEY (land_id) REFERENCES user_management.land_parcels(land_id),
    UNIQUE (land_id, timestamp)
);

SELECT create_hypertable('raw_soil_data', 'timestamp');

CREATE INDEX ON raw_soil_data (land_id, timestamp);
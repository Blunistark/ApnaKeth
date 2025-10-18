# Quick Database Reinitialization Script

# Wait for databases to be healthy
Write-Host "Waiting for databases to be healthy..."
Start-Sleep -Seconds 5

# Initialize user_management database
Write-Host "`nInitializing user_management database..."
docker compose exec -T user-db psql -U postgres -d user_management <<'EOF'
CREATE TABLE IF NOT EXISTS users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR UNIQUE NOT NULL,
    password_hash VARCHAR NOT NULL,
    name VARCHAR NOT NULL,
    phone VARCHAR,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS farmer_profiles (
    farmer_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(user_id) ON DELETE CASCADE,
    location VARCHAR,
    farm_size FLOAT,
    primary_crop_types TEXT[],
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS land_parcels (
    land_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    farmer_id UUID REFERENCES farmer_profiles(farmer_id) ON DELETE CASCADE,
    name VARCHAR NOT NULL,
    coordinates JSONB NOT NULL,
    area FLOAT,
    crop_type VARCHAR,
    registration_date TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS analysis_requests (
    request_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID REFERENCES land_parcels(land_id) ON DELETE CASCADE,
    farmer_id UUID,
    requested_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    completed_at TIMESTAMPTZ
);
EOF

# Initialize temporal_data database
Write-Host "`nInitializing temporal_data database..."
docker compose exec -T temporal-db psql -U postgres -d temporal_data <<'EOF'
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

CREATE TABLE IF NOT EXISTS raw_ndvi_data (
    id UUID DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    ndvi_value FLOAT,
    latitude FLOAT,
    longitude FLOAT,
    satellite_source VARCHAR,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (id, timestamp)
);

SELECT create_hypertable('raw_ndvi_data', 'timestamp', if_not_exists => TRUE);
CREATE INDEX IF NOT EXISTS idx_ndvi_land_time ON raw_ndvi_data (land_id, timestamp);

CREATE TABLE IF NOT EXISTS raw_weather_data (
    id UUID DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    temperature FLOAT,
    rainfall FLOAT,
    humidity FLOAT,
    wind_speed FLOAT,
    source VARCHAR,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (id, timestamp)
);

SELECT create_hypertable('raw_weather_data', 'timestamp', if_not_exists => TRUE);
CREATE INDEX IF NOT EXISTS idx_weather_land_time ON raw_weather_data (land_id, timestamp);

CREATE TABLE IF NOT EXISTS raw_soil_data (
    id UUID DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    soil_moisture FLOAT,
    ph_level FLOAT,
    nitrogen FLOAT,
    phosphorus FLOAT,
    potassium FLOAT,
    source VARCHAR,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (id, timestamp)
);

SELECT create_hypertable('raw_soil_data', 'timestamp', if_not_exists => TRUE);
CREATE INDEX IF NOT EXISTS idx_soil_land_time ON raw_soil_data (land_id, timestamp);
EOF

# Initialize analyzed_results database
Write-Host "`nInitializing analyzed_results database..."
docker compose exec -T analyzed-db psql -U postgres -d analyzed_results <<'EOF'
CREATE TABLE IF NOT EXISTS ml_vi_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    vegetation_health_score FLOAT NOT NULL,
    stress_indicators JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_ml_vi_results_land_id ON ml_vi_results(land_id);

CREATE TABLE IF NOT EXISTS hvsi_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    ndvi_map_url TEXT,
    health_classification VARCHAR,
    gridded_data JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_hvsi_results_land_id ON hvsi_results(land_id);

CREATE TABLE IF NOT EXISTS envi_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    spectral_analysis JSONB,
    crop_type_prediction VARCHAR,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_envi_results_land_id ON envi_results(land_id);

CREATE TABLE IF NOT EXISTS weather_soil_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    soil_health_score FLOAT NOT NULL,
    intervention_recommendations TEXT,
    predictions JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_weather_soil_results_land_id ON weather_soil_results(land_id);

CREATE TABLE IF NOT EXISTS fcnn_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    soil_properties JSONB,
    fertility_assessment VARCHAR,
    nutrient_analysis JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_fcnn_results_land_id ON fcnn_results(land_id);
EOF

Write-Host "`n✅ All databases initialized successfully!"

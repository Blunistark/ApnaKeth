-- SQL schema for analyzed results in PostgreSQL

-- Table: ml_vi_results
CREATE TABLE IF NOT EXISTS ml_vi_results (
    id UUID PRIMARY KEY,
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    vegetation_health_score FLOAT NOT NULL,
    stress_indicators JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_ml_vi_results_land_id ON ml_vi_results(land_id);

-- Table: hvsi_results
CREATE TABLE IF NOT EXISTS hvsi_results (
    id UUID PRIMARY KEY,
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    ndvi_map_url TEXT,
    health_classification VARCHAR,
    gridded_data JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_hvsi_results_land_id ON hvsi_results(land_id);

-- Table: envi_results
CREATE TABLE IF NOT EXISTS envi_results (
    id UUID PRIMARY KEY,
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    spectral_analysis JSONB,
    crop_type_prediction VARCHAR,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_envi_results_land_id ON envi_results(land_id);

-- Table: weather_soil_results
CREATE TABLE IF NOT EXISTS weather_soil_results (
    id UUID PRIMARY KEY,
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    soil_health_score FLOAT NOT NULL,
    intervention_recommendations TEXT,
    predictions JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_weather_soil_results_land_id ON weather_soil_results(land_id);

-- Table: fcnn_results
CREATE TABLE IF NOT EXISTS fcnn_results (
    id UUID PRIMARY KEY,
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    soil_properties JSONB,
    fertility_assessment VARCHAR,
    nutrient_analysis JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_fcnn_results_land_id ON fcnn_results(land_id);
-- SQL schema for analyzed results in PostgreSQL

-- Table: ml_vi_results
CREATE TABLE ml_vi_results (
    id UUID PRIMARY KEY,
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    vegetation_health_score FLOAT NOT NULL,
    stress_indicators JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (land_id) REFERENCES land_parcels(land_id)
);
CREATE INDEX idx_ml_vi_results_land_id ON ml_vi_results(land_id);

-- Table: hvsi_results
CREATE TABLE hvsi_results (
    id UUID PRIMARY KEY,
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    ndvi_map_url TEXT,
    health_classification VARCHAR,
    gridded_data JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (land_id) REFERENCES land_parcels(land_id)
);
CREATE INDEX idx_hvsi_results_land_id ON hvsi_results(land_id);

-- Table: envi_results
CREATE TABLE envi_results (
    id UUID PRIMARY KEY,
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    spectral_analysis JSONB,
    crop_type_prediction VARCHAR,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (land_id) REFERENCES land_parcels(land_id)
);
CREATE INDEX idx_envi_results_land_id ON envi_results(land_id);

-- Table: weather_soil_results
CREATE TABLE weather_soil_results (
    id UUID PRIMARY KEY,
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    soil_health_score FLOAT NOT NULL,
    intervention_recommendations TEXT,
    predictions JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (land_id) REFERENCES land_parcels(land_id)
);
CREATE INDEX idx_weather_soil_results_land_id ON weather_soil_results(land_id);

-- Table: fcnn_results
CREATE TABLE fcnn_results (
    id UUID PRIMARY KEY,
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    soil_properties JSONB,
    fertility_assessment VARCHAR,
    nutrient_analysis JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (land_id) REFERENCES land_parcels(land_id)
);
CREATE INDEX idx_fcnn_results_land_id ON fcnn_results(land_id);
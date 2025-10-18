-- SQL schema for user management in PostgreSQL

-- Table for storing user information
CREATE TABLE IF NOT EXISTS users (
    user_id UUID PRIMARY KEY,
    email VARCHAR UNIQUE NOT NULL,
    password_hash VARCHAR NOT NULL,
    name VARCHAR NOT NULL,
    phone VARCHAR,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- Table for storing farmer profiles
CREATE TABLE IF NOT EXISTS farmer_profiles (
    farmer_id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(user_id) ON DELETE CASCADE,
    location VARCHAR,
    farm_size FLOAT,
    primary_crop_types TEXT[],
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- Table for storing land parcels
CREATE TABLE IF NOT EXISTS land_parcels (
    land_id UUID PRIMARY KEY,
    farmer_id UUID REFERENCES farmer_profiles(farmer_id) ON DELETE CASCADE,
    name VARCHAR NOT NULL,
    coordinates JSONB NOT NULL,
    area FLOAT,
    crop_type VARCHAR,
    registration_date TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    CONSTRAINT fk_farmer FOREIGN KEY (farmer_id) REFERENCES farmer_profiles(farmer_id)
);

-- Table for storing analysis requests
CREATE TABLE IF NOT EXISTS analysis_requests (
    request_id UUID PRIMARY KEY,
    land_id UUID REFERENCES land_parcels(land_id) ON DELETE CASCADE,
    farmer_id UUID,
    requested_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    completed_at TIMESTAMPTZ,
    CONSTRAINT fk_land FOREIGN KEY (land_id) REFERENCES land_parcels(land_id)
);
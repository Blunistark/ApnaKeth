# Running with Local ML Services + Docker Databases

Since your ML services are running locally (ports 8002, 8003, 8004), you only need to:
1. Run databases in Docker
2. Run backend API locally (Node.js)

## Step 1: Create Root .env File

Create `.env` in project root with database passwords:

```bash
# Database Passwords
TEMPORAL_DB_PASSWORD=temporal_pass_2024
ANALYZED_DB_PASSWORD=analyzed_pass_2024
USER_DB_PASSWORD=user_pass_2024
```

## Step 2: Start Only Database Containers

```powershell
# Start only the 3 databases (not ML services)
docker compose up -d temporal-db analyzed-db user-db

# Wait for healthy status
docker compose ps

# Should show:
# temporal-db    healthy
# analyzed-db    healthy  
# user-db        healthy
```

## Step 3: Initialize Database Schemas

```powershell
# Initialize TimescaleDB (will fail on foreign key - we'll fix that)
docker compose exec temporal-db psql -U postgres -d temporal_data

# In psql, run:
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

# Exit psql
\q

# Initialize user_management database FIRST (has land_parcels table)
docker compose exec user-db psql -U postgres -d user_management -c "
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR UNIQUE NOT NULL,
    password_hash VARCHAR NOT NULL,
    name VARCHAR NOT NULL,
    phone VARCHAR,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE farmer_profiles (
    farmer_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(user_id) ON DELETE CASCADE,
    location VARCHAR,
    farm_size FLOAT,
    primary_crop_types TEXT[],
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE land_parcels (
    land_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    farmer_id UUID REFERENCES farmer_profiles(farmer_id) ON DELETE CASCADE,
    name VARCHAR NOT NULL,
    coordinates JSONB NOT NULL,
    area FLOAT,
    crop_type VARCHAR,
    registration_date TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE analysis_requests (
    request_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID REFERENCES land_parcels(land_id) ON DELETE CASCADE,
    farmer_id UUID,
    requested_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    completed_at TIMESTAMPTZ
);
"

# NOW initialize temporal_data (skip foreign keys for now)
docker compose exec temporal-db psql -U postgres -d temporal_data -c "
CREATE TABLE raw_ndvi_data (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    ndvi_value FLOAT,
    latitude FLOAT,
    longitude FLOAT,
    satellite_source VARCHAR,
    created_at TIMESTAMPTZ DEFAULT NOW()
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
    created_at TIMESTAMPTZ DEFAULT NOW()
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
    created_at TIMESTAMPTZ DEFAULT NOW()
);

SELECT create_hypertable('raw_soil_data', 'timestamp');
CREATE INDEX ON raw_soil_data (land_id, timestamp);
"

# Initialize analyzed_results database
docker compose exec analyzed-db psql -U postgres -d analyzed_results -c "
CREATE TABLE ml_vi_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    vegetation_health_score FLOAT NOT NULL,
    stress_indicators JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_ml_vi_results_land_id ON ml_vi_results(land_id);

CREATE TABLE hvsi_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    ndvi_map_url TEXT,
    health_classification VARCHAR,
    gridded_data JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_hvsi_results_land_id ON hvsi_results(land_id);

CREATE TABLE envi_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    spectral_analysis JSONB,
    crop_type_prediction VARCHAR,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_envi_results_land_id ON envi_results(land_id);

CREATE TABLE weather_soil_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    soil_health_score FLOAT NOT NULL,
    intervention_recommendations TEXT,
    predictions JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_weather_soil_results_land_id ON weather_soil_results(land_id);

CREATE TABLE fcnn_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    land_id UUID NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    soil_properties JSONB,
    fertility_assessment VARCHAR,
    nutrient_analysis JSONB,
    confidence FLOAT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_fcnn_results_land_id ON fcnn_results(land_id);
"
```

## Step 4: Setup Backend API

```powershell
cd backend-api

# Check if package.json exists
ls package.json

# Install dependencies
npm install

# Create .env file in backend-api directory
echo "
DB_USER_HOST=localhost
DB_USER_PORT=5434
DB_USER_NAME=user_management
DB_USER_USER=postgres
DB_USER_PASSWORD=user_pass_2024

DB_ANALYZED_HOST=localhost
DB_ANALYZED_PORT=5433
DB_ANALYZED_NAME=analyzed_results
DB_ANALYZED_USER=postgres
DB_ANALYZED_PASSWORD=analyzed_pass_2024

JWT_SECRET=your_super_secret_jwt_key_change_this_in_production_12345
JWT_ACCESS_EXPIRY=1h
JWT_REFRESH_EXPIRY=7d

NODE_ENV=development
PORT=3000
" > .env
```

## Step 5: Start Backend API

```powershell
# From backend-api directory
npm start

# Or if no start script:
node src/server.js

# Should show:
# Server running on port 3000
```

## Step 6: Test the System

**Test Backend:**
```powershell
curl http://localhost:3000/health
# Expected: {"status":"ok"}
```

**Test ML Services (already running):**
```powershell
curl http://localhost:8002/health
curl http://localhost:8003/health
curl http://localhost:8004/health
```

**Test Database Connections:**
```powershell
# Connect to user database
docker compose exec user-db psql -U postgres -d user_management -c "\dt"

# Should list: users, farmer_profiles, land_parcels, analysis_requests
```

## Architecture Diagram

```
┌───────────────────────────────────────────────┐
│          Your Local Machine (Windows)          │
├───────────────────────────────────────────────┤
│                                               │
│  Python venv (Local)                          │
│  ├─ ML VI Service      :8002                  │
│  ├─ HVSI-ENVI Service  :8003                  │
│  └─ Weather-Soil Svc   :8004                  │
│                                               │
│  Node.js (Local)                              │
│  └─ Backend API        :3000                  │
│                                               │
└───────────┬───────────────────────────────────┘
            │
            ↓ localhost:5432, 5433, 5434
┌───────────────────────────────────────────────┐
│          Docker Containers                     │
├───────────────────────────────────────────────┤
│  temporal-db    (TimescaleDB)    :5432        │
│  analyzed-db    (PostgreSQL)     :5433        │
│  user-db        (PostgreSQL)     :5434        │
└───────────────────────────────────────────────┘
```

## Quick Start Commands

```powershell
# Terminal 1: Databases (Docker)
docker compose up -d temporal-db analyzed-db user-db

# Terminal 2: Backend API
cd backend-api
npm install
npm start

# Terminal 3-5: ML Services (already running)
# (Keep your existing ML service windows open)

# Terminal 6: Testing
curl http://localhost:3000/health
curl http://localhost:8002/health
curl http://localhost:8003/health
curl http://localhost:8004/health
```

## Stopping Services

```powershell
# Stop databases
docker compose down

# Stop backend API (Ctrl+C in its terminal)

# Stop ML services (Ctrl+C in each terminal)
```

---

**Status:** Ready to run databases in Docker + backend API locally + ML services locally!

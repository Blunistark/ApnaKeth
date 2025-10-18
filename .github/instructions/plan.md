# GitHub Copilot Build Plan Document

Here's a comprehensive prompt/plan document you can use with GitHub Copilot to build your agricultural analysis microservices system step by step :[1][5]

***

## **PROJECT: Agricultural Analysis Microservices Platform**

### **Tech Stack**
- **Backend Services:** Python FastAPI for ML services, Node.js/Express for API
- **Databases:** TimescaleDB (temporal data), PostgreSQL (analyzed results & user management)
- **Containerization:** Docker with Docker Compose
- **ML Frameworks:** scikit-learn, TensorFlow/PyTorch
- **Message Queue:** RabbitMQ for event-driven communication
- **Authentication:** JWT tokens

***

## **Phase 1: Database Setup**

### Prompt for Copilot:
```
Create a Docker Compose file with three PostgreSQL database containers:

1. TimescaleDB container named "temporal-db" for storing time-series data
   - Database name: temporal_data
   - Expose port 5432
   - Create volume: temporal_data

2. PostgreSQL container named "analyzed-db" for storing ML analysis results
   - Database name: analyzed_results
   - Expose port 5433
   - Create volume: analyzed_data

3. PostgreSQL container named "user-db" for user authentication and land management
   - Database name: user_management
   - Expose port 5434
   - Create volume: user_data

Include environment variables for credentials using .env file
Create a shared network called "agri-network" with bridge driver
```

### Next Prompt:
```
Create SQL schema files for each database:

temporal_data schema (temporal-schema.sql):
- Table: raw_ndvi_data
  Columns: id (UUID primary key), land_id (UUID foreign key), timestamp (TIMESTAMPTZ), ndvi_value (FLOAT), latitude (FLOAT), longitude (FLOAT), satellite_source (VARCHAR), created_at (TIMESTAMPTZ)
  Create hypertable on timestamp column
  Add index on land_id and timestamp

- Table: raw_weather_data
  Columns: id (UUID), land_id (UUID), timestamp (TIMESTAMPTZ), temperature (FLOAT), rainfall (FLOAT), humidity (FLOAT), wind_speed (FLOAT), source (VARCHAR), created_at (TIMESTAMPTZ)
  Create hypertable on timestamp column
  Add index on land_id and timestamp

- Table: raw_soil_data
  Columns: id (UUID), land_id (UUID), timestamp (TIMESTAMPTZ), soil_moisture (FLOAT), ph_level (FLOAT), nitrogen (FLOAT), phosphorus (FLOAT), potassium (FLOAT), source (VARCHAR), created_at (TIMESTAMPTZ)
  Create hypertable on timestamp column
  Add index on land_id and timestamp

analyzed_results schema (analyzed-schema.sql):
- Table: ml_vi_results
  Columns: id (UUID), land_id (UUID), timestamp (TIMESTAMPTZ), vegetation_health_score (FLOAT), stress_indicators (JSONB), confidence (FLOAT), created_at (TIMESTAMPTZ)
  Add index on land_id

- Table: hvsi_results
  Columns: id (UUID), land_id (UUID), timestamp (TIMESTAMPTZ), ndvi_map_url (TEXT), health_classification (VARCHAR), gridded_data (JSONB), confidence (FLOAT), created_at (TIMESTAMPTZ)
  Add index on land_id

- Table: envi_results
  Columns: id (UUID), land_id (UUID), timestamp (TIMESTAMPTZ), spectral_analysis (JSONB), crop_type_prediction (VARCHAR), confidence (FLOAT), created_at (TIMESTAMPTZ)
  Add index on land_id

- Table: weather_soil_results
  Columns: id (UUID), land_id (UUID), timestamp (TIMESTAMPTZ), soil_health_score (FLOAT), intervention_recommendations (TEXT), predictions (JSONB), confidence (FLOAT), created_at (TIMESTAMPTZ)
  Add index on land_id

- Table: fcnn_results
  Columns: id (UUID), land_id (UUID), timestamp (TIMESTAMPTZ), soil_properties (JSONB), fertility_assessment (VARCHAR), nutrient_analysis (JSONB), confidence (FLOAT), created_at (TIMESTAMPTZ)
  Add index on land_id

user_management schema (user-schema.sql):
- Table: users
  Columns: user_id (UUID primary key), email (VARCHAR unique), password_hash (VARCHAR), name (VARCHAR), phone (VARCHAR), created_at (TIMESTAMPTZ), updated_at (TIMESTAMPTZ)
  Add index on email

- Table: farmer_profiles
  Columns: farmer_id (UUID primary key), user_id (UUID foreign key to users), location (VARCHAR), farm_size (FLOAT), primary_crop_types (ARRAY), created_at (TIMESTAMPTZ)
  Add index on user_id

- Table: land_parcels
  Columns: land_id (UUID primary key), farmer_id (UUID foreign key to farmer_profiles), name (VARCHAR), coordinates (JSONB array of lat/lng points), polygon_boundary (GEOMETRY), area (FLOAT), crop_type (VARCHAR), registration_date (TIMESTAMPTZ), is_active (BOOLEAN)
  Add spatial index on polygon_boundary
  Add index on farmer_id

- Table: analysis_requests
  Columns: request_id (UUID primary key), land_id (UUID), farmer_id (UUID), requested_at (TIMESTAMPTZ), status (VARCHAR: pending/processing/completed/failed), completed_at (TIMESTAMPTZ)
  Add index on land_id and status

Include proper foreign key constraints and timestamps with automatic created_at/updated_at
```

***

## **Phase 2: Data Ingestion Service**

### Prompt for Copilot:
```
Create a Python FastAPI microservice for data ingestion with the following structure:

Project structure:
data-ingestion-service/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── temporal_models.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── sentinel_service.py
│   │   ├── weather_service.py
│   │   └── soil_service.py
│   ├── tasks/
│   │   ├── __init__.py
│   │   └── data_fetcher.py
│   └── utils/
│       ├── __init__.py
│       └── rabbitmq.py
├── requirements.txt
├── Dockerfile
└── .env.example

main.py requirements:
- FastAPI app with health check endpoint
- Startup event to initialize database connection to TimescaleDB
- Startup event to initialize RabbitMQ connection
- Background task scheduler using APScheduler to run data fetching every 6 hours

config.py requirements:
- Load environment variables for:
  * TEMPORAL_DB_HOST, TEMPORAL_DB_PORT, TEMPORAL_DB_NAME, TEMPORAL_DB_USER, TEMPORAL_DB_PASSWORD
  * SENTINEL_API_KEY, OPENWEATHER_API_KEY, FAO_API_KEY
  * RABBITMQ_HOST, RABBITMQ_PORT
- Use pydantic Settings for configuration

database.py requirements:
- SQLAlchemy async engine setup for TimescaleDB connection
- Session management with dependency injection
- Connection pool configuration

sentinel_service.py requirements:
- Class SentinelDataFetcher with methods:
  * fetch_ndvi_data(land_id: str, coordinates: dict, start_date: str, end_date: str)
  * Make async HTTP requests to Sentinel Hub API
  * Process satellite imagery to extract NDVI values
  * Return list of NDVI data points with timestamps
- Handle API errors and rate limiting
- Include logging

weather_service.py requirements:
- Class WeatherDataFetcher with methods:
  * fetch_weather_data(land_id: str, latitude: float, longitude: float, start_date: str, end_date: str)
  * Call OpenWeather API for historical and current weather
  * Extract temperature, rainfall, humidity, wind_speed
  * Return list of weather data points
- Handle API errors with retries
- Include logging

soil_service.py requirements:
- Class SoilDataFetcher with methods:
  * fetch_soil_data(land_id: str, coordinates: dict)
  * Call FAO Soil API for soil properties
  * Extract moisture, pH, NPK values
  * Return soil data
- Handle API errors
- Include logging

data_fetcher.py requirements:
- Background task function: fetch_all_land_data()
  * Query user_db to get all active land parcels
  * For each land parcel, call all three data fetchers
  * Insert fetched data into temporal_db tables
  * Publish RabbitMQ message with event: "new_data_available" and land_id
  * Handle errors per land parcel without stopping entire batch
- Include comprehensive error logging

rabbitmq.py requirements:
- RabbitMQ connection manager class
- Methods to publish messages to "data_ingestion" exchange
- Message format: {"event": "new_data_available", "land_id": "uuid", "timestamp": "iso8601", "data_types": ["ndvi", "weather", "soil"]}

requirements.txt must include:
fastapi, uvicorn, sqlalchemy, asyncpg, pydantic, httpx, pika, python-dotenv, apscheduler, psycopg2-binary

Dockerfile requirements:
- Use python:3.11-slim base image
- Set working directory to /app
- Copy requirements and install dependencies
- Copy app directory
- Expose port 8001
- CMD to run uvicorn with reload
```

***

## **Phase 3: ML Analysis Services**

### Prompt for Copilot (ML VI Service):
```
Create a Python microservice for ML VI Analysis (93% accuracy NDVI vegetation index analysis):

Project structure:
ml-vi-service/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models/
│   │   ├── ml_model.py
│   │   └── schemas.py
│   ├── services/
│   │   └── analysis_service.py
│   └── utils/
│       └── rabbitmq_consumer.py
├── trained_models/
│   └── ml_vi_model.pkl
├── requirements.txt
└── Dockerfile

main.py requirements:
- FastAPI app with health endpoint
- Startup: Connect to temporal_db and analyzed_db
- Startup: Initialize RabbitMQ consumer listening to "data_ingestion" exchange
- When message received with event="new_data_available", trigger analysis for that land_id

ml_model.py requirements:
- Class MLVIModel:
  * load_model() - Load pre-trained scikit-learn model from ml_vi_model.pkl
  * predict(ndvi_data: list) - Process NDVI time series data
  * calculate_vegetation_health_score(ndvi_values: array) - Return score 0-100
  * detect_stress_indicators(ndvi_values: array) - Return dict with stress types
- Include feature engineering: moving averages, trend analysis, seasonal decomposition

analysis_service.py requirements:
- Class AnalysisService:
  * async analyze_land(land_id: str)
    - Query temporal_db for raw_ndvi_data WHERE land_id = input_land_id AND timestamp > now() - interval '30 days'
    - Preprocess data: handle missing values, normalize
    - Pass to MLVIModel for prediction
    - Calculate confidence score
    - Insert results into analyzed_db.ml_vi_results table
    - Log completion
  * Handle errors gracefully
  * Add performance metrics logging (processing time)

rabbitmq_consumer.py requirements:
- Consume messages from "data_ingestion" exchange with routing key "new_data_available"
- Extract land_id from message
- Call AnalysisService.analyze_land(land_id)
- Acknowledge message only after successful processing
- Handle failures with retry logic (max 3 retries)

requirements.txt:
fastapi, uvicorn, sqlalchemy, asyncpg, scikit-learn, numpy, pandas, pika, joblib, python-dotenv

Dockerfile:
- Python 3.11-slim
- Install requirements
- Copy trained_models directory
- Expose port 8002
- Run uvicorn
```

### Repeat Similar Prompts For:
1. **H VSI + ENVI Analysis Service** (port 8003) - With TensorFlow/PyTorch models for hybrid ensemble and spectral analysis
2. **Weather + Soil Analysis Service** (port 8004) - With Bi-LSTM-ATTN-CRF and FCNN models

***

## **Phase 4: Backend API Service**

### Prompt for Copilot:
```
Create a Node.js Express backend API for farmer-facing application:

Project structure:
backend-api/
├── src/
│   ├── server.js
│   ├── config/
│   │   ├── database.js
│   │   └── jwt.js
│   ├── models/
│   │   ├── User.js
│   │   ├── FarmerProfile.js
│   │   └── LandParcel.js
│   ├── routes/
│   │   ├── auth.js
│   │   ├── farmers.js
│   │   ├── lands.js
│   │   └── analysis.js
│   ├── controllers/
│   │   ├── authController.js
│   │   ├── farmerController.js
│   │   ├── landController.js
│   │   └── analysisController.js
│   ├── middleware/
│   │   ├── authMiddleware.js
│   │   └── errorHandler.js
│   └── utils/
│       └── validation.js
├── package.json
├── Dockerfile
└── .env.example

server.js requirements:
- Express app setup with CORS enabled
- Connect to user_db and analyzed_db PostgreSQL databases
- Mount routes: /api/auth, /api/farmers, /api/lands, /api/analysis
- Global error handling middleware
- Listen on port 3000

authController.js requirements:
- POST /register - Create user account with hashed password using bcrypt
- POST /login - Validate credentials, return JWT access token (expires 1h) and refresh token (expires 7d)
- POST /refresh - Validate refresh token and issue new access token
- GET /me - Return current user profile (requires JWT authentication)

landController.js requirements:
- POST /lands - Create new land parcel for authenticated farmer
  * Validate coordinates array (must be valid polygon)
  * Calculate area from coordinates
  * Store in user_db.land_parcels table with farmer_id from JWT
  * Return created land object with land_id
- GET /lands - Get all lands for authenticated farmer
  * Query user_db.land_parcels WHERE farmer_id = current_user
  * Return array of land parcels
- GET /lands/:land_id - Get specific land details
  * Verify land belongs to authenticated farmer
  * Return land details
- PUT /lands/:land_id - Update land information
- DELETE /lands/:land_id - Soft delete (set is_active = false)

analysisController.js requirements:
- GET /analysis/:land_id/latest - Get latest analysis results for a specific land
  * Verify land belongs to authenticated farmer
  * Query analyzed_db for latest ml_vi_results, hvsi_results, envi_results, weather_soil_results, fcnn_results WHERE land_id = input
  * Join all results and return comprehensive analysis object
- GET /analysis/:land_id/history - Get historical analysis results
  * Query analyzed_db with date range filter
  * Return time-series data for all analysis types
- GET /analysis/:land_id/recommendations - Get AI-generated recommendations
  * Fetch latest analysis results
  * Use MCP agent to generate natural language recommendations
  * Return recommendations text

authMiddleware.js requirements:
- Verify JWT token from Authorization Bearer header
- Decode token and attach user object to req.user
- Return 401 if token invalid or expired
- Return 403 if user doesn't have required permissions

package.json dependencies:
express, pg, bcrypt, jsonwebtoken, cors, dotenv, joi (validation), helmet (security)

Dockerfile:
- Node 18-alpine
- npm install
- Expose port 3000
- CMD node src/server.js
```

***

## **Phase 5: Integration & Testing**

### Final Prompt:
```
Update the main docker-compose.yml file to orchestrate all services:

Services to include:
1. temporal-db (TimescaleDB)
2. analyzed-db (PostgreSQL)
3. user-db (PostgreSQL)
4. data-ingestion (depends on temporal-db, user-db)
5. ml-vi-analysis (depends on temporal-db, analyzed-db)
6. hvsi-envi-analysis (depends on temporal-db, analyzed-db)
7. weather-soil-analysis (depends on temporal-db, analyzed-db)
8. backend-api (depends on user-db, analyzed-db)
9. rabbitmq (official RabbitMQ image with management plugin)

All services must:
- Be on the same "agri-network" network
- Have proper health checks
- Include restart: unless-stopped policy
- Use environment variables from .env file
- Have proper depends_on with condition: service_healthy

Add volume mounts for:
- Database persistence
- Model files (mounted read-only into ML services)

Include comments explaining each service configuration
```

# Agricultural Analysis Microservices Platform - Project Instructions

## Project Overview
This is a microservices-based agricultural analysis platform that processes satellite data (Sentinel-2), weather data (OpenWeather), and soil data (FAO) to provide ML-powered crop health insights to farmers. The system uses multiple specialized ML models (ML VI, H VSI, ENVI, Bi-LSTM-ATTN-CRF, FCNN) to analyze NDVI, spectral data, weather patterns, and soil properties.

**Key Features:**
- Real-time satellite data ingestion and processing
- Multi-model ML analysis pipeline (93%, 78.3%, 89%, 92%, 91% accuracy models)
- Land-based analysis filtering (only analyzes data for registered farmer land parcels)
- Event-driven architecture with RabbitMQ message queuing
- JWT-authenticated farmer portal with land management
- MCP agent integration for conversational UI

## Tech Stack

### Backend Services
- **Python FastAPI** (3.11+) - ML analysis microservices, data ingestion
- **Node.js/Express** (18+) - User-facing API, authentication
- **RabbitMQ** (3.12+) - Message broker for event-driven communication

### Databases
- **TimescaleDB** (PostgreSQL 15 + TimescaleDB extension) - Temporal storage for raw satellite/weather/soil data
- **PostgreSQL 15** - Analyzed results storage and user management

### ML/Data Science
- **scikit-learn** - ML VI model (vegetation index analysis)
- **TensorFlow/PyTorch** - H VSI, ENVI, Bi-LSTM-ATTN-CRF, FCNN models
- **NumPy, Pandas** - Data preprocessing and feature engineering

### Infrastructure
- **Docker & Docker Compose** - Container orchestration
- **GitHub Actions** - CI/CD pipeline
- **Nginx** - Reverse proxy (production)

### Frontend (Future)
- **React** - User dashboard
- **Leaflet/MapBox** - Interactive land selection maps

## Project Structure

```
agricultural-analysis-platform/
├── .github/
│   ├── copilot-instructions.md          # This file
│   ├── workflows/
│   │   ├── ci.yml                        # Run tests on PR
│   │   └── docker-build.yml              # Build and push images
├── data-ingestion-service/
│   ├── app/
│   │   ├── main.py                       # FastAPI entrypoint
│   │   ├── config.py                     # Env vars with pydantic
│   │   ├── database.py                   # SQLAlchemy async setup
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── temporal_models.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── sentinel_service.py       # Fetch Sentinel-2 NDVI
│   │   │   ├── weather_service.py        # OpenWeather API calls
│   │   │   └── soil_service.py           # FAO soil data
│   │   ├── tasks/
│   │   │   ├── __init__.py
│   │   │   └── data_fetcher.py           # Background jobs (APScheduler)
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── rabbitmq.py
│   ├── tests/
│   │   └── __init__.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── ml-vi-service/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   │   ├── ml_model.py
│   │   │   └── schemas.py
│   │   ├── services/
│   │   │   └── analysis_service.py
│   │   └── utils/
│   │       └── rabbitmq_consumer.py
│   ├── trained_models/
│   │   └── ml_vi_model.pkl
│   ├── tests/
│   │   └── __init__.py
│   ├── requirements.txt
│   └── Dockerfile
├── hvsi-envi-service/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   │   ├── hvsi_model.py
│   │   │   └── envi_model.py
│   │   ├── services/
│   │   │   └── analysis_service.py
│   │   └── utils/
│   │       └── rabbitmq_consumer.py
│   ├── trained_models/
│   │   ├── hvsi_model.h5
│   │   └── envi_model.pth
│   ├── tests/
│   │   └── __init__.py
│   ├── requirements.txt
│   └── Dockerfile
├── weather-soil-service/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   │   ├── bilstm_model.py
│   │   │   └── fcnn_model.py
│   │   ├── services/
│   │   │   └── analysis_service.py
│   │   └── utils/
│   │       └── rabbitmq_consumer.py
│   ├── trained_models/
│   │   ├── bilstm_model.pth
│   │   └── fcnn_model.pth
│   ├── tests/
│   │   └── __init__.py
│   ├── requirements.txt
│   └── Dockerfile
├── backend-api/
│   ├── src/
│   │   ├── server.js
│   │   ├── config/
│   │   │   ├── database.js
│   │   │   └── jwt.js
│   │   ├── models/
│   │   │   ├── User.js
│   │   │   ├── FarmerProfile.js
│   │   │   └── LandParcel.js
│   │   ├── routes/
│   │   │   ├── auth.js
│   │   │   ├── farmers.js
│   │   │   ├── lands.js
│   │   │   └── analysis.js
│   │   ├── controllers/
│   │   │   ├── authController.js
│   │   │   ├── farmerController.js
│   │   │   ├── landController.js
│   │   │   └── analysisController.js
│   │   ├── middleware/
│   │   │   ├── authMiddleware.js
│   │   │   └── errorHandler.js
│   │   └── utils/
│   │       └── validation.js
│   ├── tests/
│   │   └── integration
│   ├── package.json
│   ├── Dockerfile
│   └── .env.example
├── database/
│   ├── temporal-schema.sql
│   ├── analyzed-schema.sql
│   └── user-schema.sql
├── docker-compose.yml
├── docker-compose.prod.yml
├── docker-compose.test.yml
├── .env.example
├── .gitignore
└── README.md
```

## Database Schemas

### TimescaleDB (temporal_data)
**Tables:** `raw_ndvi_data`, `raw_weather_data`, `raw_soil_data`
- All tables are hypertables partitioned by `timestamp`
- All queries MUST filter by `land_id` to ensure farmer-specific analysis
- Indexes on `(land_id, timestamp)` for fast queries

### PostgreSQL (analyzed_results)
**Tables:** `ml_vi_results`, `hvsi_results`, `envi_results`, `weather_soil_results`, `fcnn_results`
- All tables indexed on `land_id`
- Store ML prediction outputs with confidence scores

### PostgreSQL (user_management)
**Tables:** `users`, `farmer_profiles`, `land_parcels`, `analysis_requests`
- `land_parcels.polygon_boundary` uses PostGIS GEOMETRY type
- `land_parcels.coordinates` stores JSON array of lat/lng points

## Development Setup

### Prerequisites
```
# Required versions
docker --version          # 24.0+
docker compose version    # 2.20+
python --version          # 3.11+
node --version            # 18+
```

### First-Time Setup
```
# 1. Clone repository
git clone <repo-url>
cd agricultural-analysis-platform

# 2. Copy environment file
cp .env.example .env
# IMPORTANT: Edit .env with your API keys (SENTINEL_API_KEY, OPENWEATHER_API_KEY)

# 3. Start all services
docker compose up --build -d

# 4. Initialize databases
docker compose exec temporal-db psql -U postgres -d temporal_data -f /docker-entrypoint-initdb.d/temporal-schema.sql
docker compose exec analyzed-db psql -U postgres -d analyzed_results -f /docker-entrypoint-initdb.d/analyzed-schema.sql
docker compose exec user-db psql -U postgres -d user_management -f /docker-entrypoint-initdb.d/user-schema.sql

# 5. Verify all services are healthy
docker compose ps
```

### Running Tests
```
# Python services (run from each service directory)
cd data-ingestion-service
python -m pytest tests/ -v --cov

# Node.js backend
cd backend-api
npm test

# Integration tests (from root)
docker compose -f docker-compose.test.yml up --abort-on-container-exit
```

### Common Development Commands
```
# View logs for specific service
docker compose logs -f data-ingestion

# Restart single service after code changes
docker compose restart ml-vi-analysis

# Access database
docker compose exec temporal-db psql -U postgres -d temporal_data

# Check RabbitMQ management UI
open http://localhost:15672  # guest/guest
```

## Coding Guidelines

### Python Services
- **ALWAYS** use async/await for database operations (`asyncpg`, `SQLAlchemy async`)
- Use Pydantic models for configuration (`config.py`) and request/response schemas
- Include type hints on all functions: `def analyze_land(land_id: str) -> dict:`
- Error handling: Use try/except with specific exceptions, log errors with `logger.error()`
- ML model loading: Load models once at startup in `@app.on_event("startup")`, not per request
- Database queries MUST filter by `land_id` to prevent data leakage between farmers

**Example:**
```
# CORRECT
async def get_ndvi_data(land_id: str, session: AsyncSession) -> list[NDVIData]:
    result = await session.execute(
        select(RawNDVIData)
        .where(RawNDVIData.land_id == land_id)
        .where(RawNDVIData.timestamp > datetime.now() - timedelta(days=30))
    )
    return result.scalars().all()

# INCORRECT - Missing land_id filter (security issue)
async def get_ndvi_data(session: AsyncSession):
    result = await session.execute(select(RawNDVIData))
    return result.scalars().all()
```

### Node.js Backend
- Use Express middleware for authentication: `router.get('/lands', authMiddleware, landController.getLands)`
- ALWAYS verify land ownership before returning data:
  ```
  const land = await Land.findByPk(land_id);
  if (land.farmer_id !== req.user.farmer_id) {
    return res.status(403).json({ error: 'Access denied' });
  }
  ```
- Use bcrypt with salt rounds >= 12 for password hashing
- JWT tokens: Access token expires 1h, refresh token expires 7d
- Validate all inputs with Joi schemas before processing

### Docker & Dependencies
- Pin exact versions in `requirements.txt` and `package.json`
- Use multi-stage builds to reduce image size
- Health checks MUST be defined for all services in docker-compose.yml
- Always use environment variables, never hardcode credentials

### Testing Requirements
- Unit tests required for all model prediction functions
- Integration tests for API endpoints with auth
- Mock external API calls (Sentinel, OpenWeather) in tests
- Minimum 80% code coverage for new code

## RabbitMQ Message Format

**Exchange:** `data_ingestion` (type: topic)

**Message structure:**
```
{
  "event": "new_data_available",
  "land_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2025-10-18T12:30:00Z",
  "data_types": ["ndvi", "weather", "soil"]
}
```

**Routing keys:**
- `data.new.ndvi` - NDVI data available
- `data.new.weather` - Weather data available
- `data.new.soil` - Soil data available
- `data.new.all` - All data types available

**Consumers:**
- ML VI service subscribes to `data.new.ndvi`
- Weather-Soil service subscribes to `data.new.weather` and `data.new.soil`
- HVSI-ENVI service subscribes to `data.new.ndvi`

## API Endpoints

### Authentication (`/api/auth`)
- `POST /register` - Create farmer account
- `POST /login` - Returns JWT access + refresh tokens
- `POST /refresh` - Get new access token
- `GET /me` - Current user profile (requires auth)

### Land Management (`/api/lands`)
- `POST /lands` - Register new land parcel (requires coordinates array)
- `GET /lands` - List all lands for authenticated farmer
- `GET /lands/:land_id` - Get specific land details
- `PUT /lands/:land_id` - Update land info
- `DELETE /lands/:land_id` - Soft delete land

### Analysis Results (`/api/analysis`)
- `GET /analysis/:land_id/latest` - Latest analysis for all models
- `GET /analysis/:land_id/history?start_date=&end_date=` - Historical results
- `GET /analysis/:land_id/recommendations` - AI-generated recommendations

## Critical Security Rules

1. **NEVER** return analysis results without verifying land ownership
2. **ALWAYS** filter database queries by `land_id` tied to authenticated farmer
3. JWT secret MUST be stored in environment variable, never committed to git
4. API keys (Sentinel, OpenWeather) must use `.env` file, not hardcoded
5. Use parameterized queries to prevent SQL injection
6. Validate and sanitize all user inputs (coordinates, dates, etc.)

## Environment Variables

Required in `.env`:
```
# Database credentials
TEMPORAL_DB_HOST=temporal-db
TEMPORAL_DB_PASSWORD=<secure-password>
ANALYZED_DB_PASSWORD=<secure-password>
USER_DB_PASSWORD=<secure-password>

# API Keys
SENTINEL_API_KEY=<your-sentinel-hub-key>
OPENWEATHER_API_KEY=<your-openweather-key>
FAO_API_KEY=<your-fao-key>

# Authentication
JWT_SECRET=<random-256-bit-string>
JWT_ACCESS_EXPIRY=1h
JWT_REFRESH_EXPIRY=7d

# RabbitMQ
RABBITMQ_HOST=rabbitmq
RABBITMQ_USER=admin
RABBITMQ_PASSWORD=<secure-password>
```

## Performance Optimization

- TimescaleDB retention policy: Compress data older than 90 days
- ML models use batch prediction (process 100 land parcels at once)
- API responses use pagination (max 50 results per page)
- Cache frequently accessed land coordinates in Redis (future)
- Database connection pools: min=5, max=20

## Troubleshooting Common Issues

**"Connection refused to temporal-db"**
- Ensure containers started in correct order (depends_on with health checks)
- Check: `docker compose logs temporal-db`

**"Model file not found"**
- ML model files must be in `trained_models/` directory
- Volume mount verified in docker-compose.yml

**"RabbitMQ consumer not receiving messages"**
- Check exchange and queue bindings: http://localhost:15672
- Verify routing keys match between publisher and consumer

**"Analysis returns empty results"**
- Verify data exists in temporal_db for that land_id
- Check time range filter (default: last 30 days)

## AI Agent Instructions

When implementing new features:
1. Follow existing project structure (place files in appropriate service directory)
2. Use async patterns for database operations in Python
3. Add authentication middleware to all protected routes
4. Filter by land_id for any farmer-facing data queries
5. Write unit tests in `tests/` directory
6. Update this instructions file if architecture changes

When debugging:
1. Check docker compose logs first
2. Verify database connections using health check endpoints
3. Test RabbitMQ message flow in management UI
4. Validate JWT tokens at https://jwt.io

**Trust these instructions.** Only search the codebase if information here is incomplete or incorrect.
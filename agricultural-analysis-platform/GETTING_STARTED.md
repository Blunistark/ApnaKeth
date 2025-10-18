# Getting Started - Agricultural Analysis Platform

## Complete Setup Guide

Follow these steps to get the platform running on your machine.

---

## Prerequisites

### Required Software

1. **Docker Desktop** (24.0+)
   - Download: https://www.docker.com/products/docker-desktop
   - Verify: `docker --version` and `docker compose version`

2. **Git** (for cloning repository)
   - Download: https://git-scm.com/downloads
   - Verify: `git --version`

3. **Text Editor** (VS Code recommended)
   - Download: https://code.visualstudio.com/

### System Requirements

- **RAM:** Minimum 8GB (16GB recommended for ML services)
- **Disk Space:** ~20GB free space
- **Network:** Stable internet connection for initial build

---

## Step-by-Step Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd agricultural-analysis-platform
```

### 2. Create Environment Variables

Copy the example environment file:

```bash
# Windows CMD
copy .env.example .env

# Windows PowerShell
cp .env.example .env

# Linux/Mac
cp .env.example .env
```

Edit `.env` file with your credentials:

```env
# Database Credentials
TEMPORAL_DB_PASSWORD=temporal_secure_pass_2024
ANALYZED_DB_PASSWORD=analyzed_secure_pass_2024
USER_DB_PASSWORD=user_secure_pass_2024

# RabbitMQ
RABBITMQ_USER=admin
RABBITMQ_PASSWORD=rabbitmq_secure_pass_2024

# API Keys (get from respective providers)
SENTINEL_API_KEY=your_sentinel_api_key_here
OPENWEATHER_API_KEY=your_openweather_api_key_here
FAO_API_KEY=your_fao_api_key_here

# JWT Secret (generate secure random string)
JWT_SECRET=your_super_secure_256_bit_secret_here
JWT_ACCESS_EXPIRY=1h
JWT_REFRESH_EXPIRY=7d
```

**Generate JWT Secret (Windows PowerShell):**

```powershell
$random = New-Object byte[] 32
[Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($random)
[Convert]::ToBase64String($random)
```

Copy the output and paste it as `JWT_SECRET` in your `.env` file.

### 3. Build ML Base Image (One-Time Setup)

**This is the longest step (~30-60 minutes) but only needs to be done once:**

```bash
docker build -f ml-base.Dockerfile -t agri-ml-base:latest .
```

**What to expect:**
- Downloads large ML libraries (PyTorch ~900MB, TensorFlow ~500MB)
- Installs all dependencies
- Creates reusable base image

**Success message:**
```
Successfully tagged agri-ml-base:latest
```

☕ **Grab a coffee!** This takes time but saves hours later.

### 4. Build All Services

Once the base image is ready:

```bash
docker compose build
```

**This should be fast (1-3 minutes) because:**
- Backend API uses Node.js (small)
- ML services use pre-built base image
- Only service-specific code is copied

### 5. Start All Services

```bash
docker compose up -d
```

**Services starting:**
- `temporal-db` - TimescaleDB on port 5432
- `analyzed-db` - PostgreSQL on port 5433
- `user-db` - PostgreSQL on port 5434
- `rabbitmq` - Message broker on ports 5672, 15672
- `data-ingestion` - API on port 8001
- `ml-vi-analysis` - API on port 8002
- `hvsi-envi-analysis` - API on port 8003
- `weather-soil-analysis` - API on port 8004
- `backend-api` - API on port 3000

### 6. Wait for Services to Be Healthy

Check service status:

```bash
docker compose ps
```

All services should show `Up (healthy)` status.

**View logs:**

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend-api
```

**Look for:**
- `database system is ready to accept connections`
- `Application startup complete`
- `Uvicorn running on http://0.0.0.0:8001`

### 7. Initialize Databases

Once databases are running:

```bash
# TimescaleDB schema
docker compose exec temporal-db psql -U postgres -d temporal_data -f /docker-entrypoint-initdb.d/temporal-schema.sql

# Analyzed results schema
docker compose exec analyzed-db psql -U postgres -d analyzed_results -f /docker-entrypoint-initdb.d/analyzed-schema.sql

# User management schema
docker compose exec user-db psql -U postgres -d user_management -f /docker-entrypoint-initdb.d/user-schema.sql
```

**Success messages:**
- `CREATE TABLE`
- `CREATE INDEX`
- `CREATE EXTENSION` (for TimescaleDB)

---

## Verify Installation

### 1. Check Service Health

```bash
# Backend API
curl http://localhost:3000/health

# Data Ingestion
curl http://localhost:8001/health

# ML VI Service
curl http://localhost:8002/health

# HVSI-ENVI Service
curl http://localhost:8003/health

# Weather-Soil Service
curl http://localhost:8004/health
```

Expected response: `{"status": "healthy"}` or similar

### 2. Access RabbitMQ Management UI

Open in browser: http://localhost:15672

- **Username:** admin
- **Password:** rabbitmq_secure_pass_2024 (from your `.env`)

You should see queues and exchanges.

### 3. Test User Registration

```bash
curl -X POST http://localhost:3000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "farmer@example.com",
    "password": "SecurePassword123!",
    "name": "Test Farmer",
    "phone": "+1234567890"
  }'
```

Expected response with JWT token.

---

## Next Steps

### Add ML Model Files

Place your trained model files in the respective directories:

- `ml-vi-service/trained_models/ml_vi_model.pkl`
- `hvsi-envi-service/trained_models/hvsi_model.h5`
- `hvsi-envi-service/trained_models/envi_model.pth`
- `weather-soil-service/trained_models/bilstm_model.pth`
- `weather-soil-service/trained_models/fcnn_model.pth`

**Restart services after adding models:**

```bash
docker compose restart ml-vi-analysis hvsi-envi-analysis weather-soil-analysis
```

### Configure API Keys

Get API keys from:

1. **Sentinel Hub:** https://www.sentinel-hub.com/
2. **OpenWeather:** https://openweathermap.org/api
3. **FAO:** http://www.fao.org/soils-portal/data-hub/

Add to `.env` file and restart:

```bash
docker compose restart data-ingestion
```

### Test Data Ingestion

The data ingestion service will automatically fetch data every 6 hours. To trigger manually:

```bash
curl -X POST http://localhost:8001/api/trigger-ingestion \
  -H "Content-Type: application/json" \
  -d '{"land_id": "your-land-id"}'
```

---

## Common Commands

### Start Services

```bash
docker compose up -d
```

### Stop Services

```bash
docker compose down
```

### View Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f ml-vi-analysis
```

### Restart Service

```bash
docker compose restart backend-api
```

### Rebuild After Code Changes

```bash
# Rebuild specific service
docker compose build ml-vi-analysis

# Restart to use new image
docker compose restart ml-vi-analysis
```

### Access Database

```bash
# TimescaleDB
docker compose exec temporal-db psql -U postgres -d temporal_data

# Analyzed DB
docker compose exec analyzed-db psql -U postgres -d analyzed_results

# User DB
docker compose exec user-db psql -U postgres -d user_management
```

### Check Service Status

```bash
docker compose ps
```

### Clean Up Everything

```bash
# Stop and remove containers, networks
docker compose down

# Also remove volumes (WARNING: deletes all data)
docker compose down -v
```

---

## Troubleshooting

### Services Won't Start

**Check environment variables:**

```bash
docker compose config
```

Look for warnings about missing variables.

**Solution:** Ensure `.env` file exists with all required variables.

---

### Database Connection Errors

**Check if databases are running:**

```bash
docker compose ps temporal-db analyzed-db user-db
```

**View database logs:**

```bash
docker compose logs temporal-db
```

**Solution:** Wait for `database system is ready to accept connections`

---

### Port Already in Use

**Error:** `Bind for 0.0.0.0:3000 failed: port is already allocated`

**Find what's using the port (Windows):**

```cmd
netstat -ano | findstr :3000
```

**Solution:** 
- Stop the conflicting service
- Or change port in `docker-compose.yml`

---

### ML Models Not Loading

**Check model files exist:**

```bash
dir ml-vi-service\trained_models
dir hvsi-envi-service\trained_models
dir weather-soil-service\trained_models
```

**Check logs:**

```bash
docker compose logs ml-vi-analysis
```

**Solution:** Ensure model files are in correct location and restart service.

---

### RabbitMQ Connection Failed

**Check RabbitMQ is running:**

```bash
docker compose logs rabbitmq
```

**Look for:** `Server startup complete`

**Access management UI:** http://localhost:15672

**Solution:** Wait for RabbitMQ to fully start (~30 seconds)

---

### Slow Performance

**Check resource usage:**

```bash
docker stats
```

**Solution:**
- Increase Docker Desktop memory allocation (Settings > Resources)
- Recommended: 8GB minimum, 16GB optimal

---

## Getting Help

1. **Check logs:** `docker compose logs -f [service-name]`
2. **Review project instructions:** `.github/instructions/project.instructions.md`
3. **Build instructions:** `BUILD_INSTRUCTIONS.md`
4. **API documentation:** Check service README files

---

## Production Deployment

For production deployment, use:

```bash
docker compose -f docker-compose.prod.yml up -d
```

**Production differences:**
- No debug mode
- Optimized settings
- No auto-reload
- Production-grade security

See `docker-compose.prod.yml` for configuration.

---

## Success Checklist

- [ ] Docker installed and running
- [ ] Repository cloned
- [ ] `.env` file created with all variables
- [ ] JWT secret generated
- [ ] ML base image built
- [ ] All services built
- [ ] Services started with `docker compose up -d`
- [ ] All services showing `healthy` status
- [ ] Databases initialized with schemas
- [ ] Health endpoints responding
- [ ] RabbitMQ accessible
- [ ] Test user registered successfully
- [ ] ML model files placed in directories
- [ ] API keys configured

**Once all checked, you're ready to use the platform! 🎉**

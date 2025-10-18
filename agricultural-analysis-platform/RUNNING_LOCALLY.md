# Local ML Services - Quick Start Guide

## ✅ Dependencies Installed Successfully!

All Python dependencies have been installed in your virtual environment:
- TensorFlow 2.15.0
- PyTorch 2.0.1
- scikit-learn 1.3.0
- FastAPI, Uvicorn, Pydantic
- Database drivers (asyncpg, psycopg2)
- RabbitMQ client (aio-pika)

## 🚀 Running ML Services Locally

### Option 1: Run All Services at Once (Recommended)

```powershell
# From project root (with venv activated)
.\run-ml-services.ps1
```

This will open 3 separate PowerShell windows for each service:
- **ML VI Service** on `http://localhost:8002`
- **HVSI-ENVI Service** on `http://localhost:8003`
- **Weather-Soil Service** on `http://localhost:8004`

### Option 2: Run Services Individually

Open 3 separate PowerShell/Terminal windows:

**Window 1 - ML VI Service:**
```powershell
cd ml-vi-service
uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload
```

**Window 2 - HVSI-ENVI Service:**
```powershell
cd hvsi-envi-service
uvicorn app.main:app --host 0.0.0.0 --port 8003 --reload
```

**Window 3 - Weather-Soil Service:**
```powershell
cd weather-soil-service
uvicorn app.main:app --host 0.0.0.0 --port 8004 --reload
```

## 🔍 Verify Services Are Running

Open a new terminal and test the health endpoints:

```powershell
# Test ML VI Service
curl http://localhost:8002/health

# Test HVSI-ENVI Service
curl http://localhost:8003/health

# Test Weather-Soil Service
curl http://localhost:8004/health
```

Or open in browser:
- http://localhost:8002/docs (ML VI API docs)
- http://localhost:8003/docs (HVSI-ENVI API docs)
- http://localhost:8004/docs (Weather-Soil API docs)

## ⚙️ Configuration

Services use default configuration with fallbacks:
- **Database:** localhost:5432, 5433, 5434 (PostgreSQL/TimescaleDB)
- **RabbitMQ:** localhost:5672 (guest/guest)
- **API Keys:** Demo keys (update `.env` file for production)

To customize, create a `.env` file in the project root:

```bash
# Database
TEMPORAL_DB_HOST=localhost
TEMPORAL_DB_PORT=5432
TEMPORAL_DB_NAME=temporal_data
TEMPORAL_DB_USER=postgres
TEMPORAL_DB_PASSWORD=your_password

# RabbitMQ
RABBITMQ_HOST=localhost
RABBITMQ_PORT=5672
RABBITMQ_USER=guest
RABBITMQ_PASSWORD=guest

# API Keys (optional for local dev)
SENTINEL_API_KEY=your_key
OPENWEATHER_API_KEY=your_key
FAO_API_KEY=not_required
```

## 🐳 Running Supporting Services (Docker)

If you need databases and RabbitMQ, run them in Docker:

```powershell
# Start only infrastructure services
docker compose up -d temporal-db analyzed-db user-db rabbitmq

# Check status
docker compose ps

# View logs
docker compose logs -f rabbitmq
```

## 🛠️ Troubleshooting

**Import Error: "BaseSettings has moved"**
✅ **FIXED** - Updated all config files to use `pydantic-settings`

**"Connection refused" to database/RabbitMQ**
- Make sure Docker containers are running: `docker compose up -d temporal-db rabbitmq`
- Or install PostgreSQL and RabbitMQ locally

**Port already in use**
- Change ports in uvicorn commands: `--port 8005`, `--port 8006`, etc.
- Or stop the process using the port

**Model files not found**
- Create placeholder models in `trained_models/` directories
- Or train actual models and place them there

## 📊 Next Steps

1. ✅ All dependencies installed
2. ✅ Config files fixed for Pydantic v2
3. 🔄 Run ML services locally (current step)
4. ⏭️ Start databases/RabbitMQ (if needed)
5. ⏭️ Test end-to-end data flow
6. ⏭️ Add actual trained ML models

## 📝 Notes

- Services run with `--reload` for auto-restart on code changes
- Each service logs to its terminal window
- Press `Ctrl+C` in each window to stop services
- Virtual environment must be activated before running services

---

**Status:** Ready to run! Execute `.\run-ml-services.ps1` or run services individually.

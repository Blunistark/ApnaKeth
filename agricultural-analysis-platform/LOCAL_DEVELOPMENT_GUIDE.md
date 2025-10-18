# Local Development Setup Guide

## Architecture Overview

**Running in Docker:**
- ✅ PostgreSQL Temporal Database (port 5435)
- ✅ PostgreSQL Analyzed Results Database (port 5433)
- ✅ PostgreSQL User Management Database (port 5434)
- ✅ RabbitMQ Message Broker (ports 5672, 15672)
- ✅ Backend API (Node.js/Express) (port 3000)
- ✅ Data Ingestion Service (port 8001)

**Running Locally (Python):**
- 🐍 ML-VI Analysis Service (port 8002)
- 🐍 HVSI-ENVI Analysis Service (port 8003)
- 🐍 Weather-Soil Analysis Service (port 8004)

## Benefits of Hybrid Setup

1. **Fast ML Development**: Edit Python code and restart services instantly
2. **Easy Debugging**: Use VS Code debugger, breakpoints, and logging
3. **Model Experimentation**: Swap models without rebuilding Docker images
4. **Resource Efficiency**: ML services use local Python, not containerized
5. **Consistent Infrastructure**: DBs and RabbitMQ in Docker ensure consistency

## Prerequisites

### 1. Install Docker Desktop
- Ensure Docker is running: `docker --version`
- Docker Compose version 2.20+

### 2. Install Python 3.11+
```powershell
python --version  # Should be 3.11 or higher
```

### 3. Install Dependencies
```powershell
# In project root
pip install -r requirements-local.txt
```

## Step-by-Step Setup

### Step 1: Start Docker Services

```powershell
# Navigate to project directory
cd D:\ApnaKeth\agricultural-analysis-platform

# Copy environment file
Copy-Item .env.local .env

# Start Docker services (DBs, RabbitMQ, Backend API)
docker compose -f docker-compose.local.yml up -d

# Verify all services are healthy
docker compose -f docker-compose.local.yml ps
```

**Expected Output:**
```
NAME                STATUS              PORTS
temporal-db         healthy             0.0.0.0:5435->5432/tcp
analyzed-db         healthy             0.0.0.0:5433->5432/tcp
user-db             healthy             0.0.0.0:5434->5432/tcp
rabbitmq            healthy             0.0.0.0:5672->5672/tcp, 0.0.0.0:15672->15672/tcp
backend-api         running             0.0.0.0:3000->3000/tcp
data-ingestion      running             0.0.0.0:8001->8001/tcp
```

### Step 2: Initialize Databases

```powershell
# Run database initialization script
.\init-dbs.ps1
```

This creates all tables in:
- `temporal_data` database
- `analyzed_results` database
- `user_management` database

### Step 3: Start ML Services Locally

Open **3 separate PowerShell terminals** and run:

**Terminal 1 - ML-VI Service:**
```powershell
.\run-ml-vi-local.ps1
```

**Terminal 2 - HVSI-ENVI Service:**
```powershell
.\run-hvsi-envi-local.ps1
```

**Terminal 3 - Weather-Soil Service:**
```powershell
.\run-weather-soil-local.ps1
```

Each service will:
1. Check Docker dependencies
2. Load environment variables from `.env.local`
3. Create/activate Python virtual environment
4. Install dependencies
5. Start FastAPI server with hot reload

### Step 4: Verify Everything is Running

**Check Services:**
```powershell
# Check Docker services
docker compose -f docker-compose.local.yml ps

# Check local Python services
curl http://localhost:8002/health  # ML-VI
curl http://localhost:8003/health  # HVSI-ENVI
curl http://localhost:8004/health  # Weather-Soil
curl http://localhost:8001/health  # Data Ingestion (Docker)
curl http://localhost:3000/health  # Backend API (Docker)
```

**Access RabbitMQ Management UI:**
```
URL: http://localhost:15672
Username: admin
Password: admin123
```

## Development Workflow

### 1. Make Code Changes
Edit Python files in any ML service:
- `ml-vi-service/app/main.py`
- `ml-vi-service/app/models/ml_model.py`
- etc.

**Uvicorn auto-reloads** when you save files! No restart needed.

### 2. Test Data Ingestion

```powershell
# Trigger data ingestion for a land parcel
curl -X POST "http://localhost:8001/ingest/{land_id}?use_real_apis=false"
```

### 3. Monitor RabbitMQ Messages

Go to http://localhost:15672 and:
1. Click **Queues** tab
2. See messages in queues:
   - `ml_vi_analysis_queue`
   - `hvsi_envi_analysis_queue`
   - `weather_soil_analysis_queue`

### 4. Check ML Service Logs

Watch the terminal where your ML service is running to see:
- RabbitMQ message received
- Analysis triggered
- Results saved to database

### 5. Query Results

```powershell
# Get latest analysis via Backend API
curl http://localhost:3000/api/analysis/{land_id}/latest
```

## Debugging ML Services

### VS Code Debugger Setup

Create `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "ML-VI Service (Debug)",
      "type": "python",
      "request": "launch",
      "module": "uvicorn",
      "args": [
        "app.main:app",
        "--host", "0.0.0.0",
        "--port", "8002",
        "--reload"
      ],
      "cwd": "${workspaceFolder}/ml-vi-service",
      "env": {
        "TEMPORAL_DB_HOST": "localhost",
        "TEMPORAL_DB_PORT": "5435",
        "ANALYZED_DB_HOST": "localhost",
        "ANALYZED_DB_PORT": "5433",
        "RABBITMQ_HOST": "localhost",
        "RABBITMQ_PORT": "5672"
      }
    }
  ]
}
```

### Set Breakpoints
1. Open `ml-vi-service/app/main.py`
2. Click left margin to set breakpoint
3. Press F5 to start debugging
4. Trigger analysis → debugger pauses at breakpoint

## Environment Variables

File: `.env.local`

```bash
# Database connections (localhost ports)
TEMPORAL_DB_HOST=localhost
TEMPORAL_DB_PORT=5435
ANALYZED_DB_HOST=localhost
ANALYZED_DB_PORT=5433
USER_DB_HOST=localhost
USER_DB_PORT=5434

# RabbitMQ (localhost)
RABBITMQ_HOST=localhost
RABBITMQ_PORT=5672
RABBITMQ_USER=admin
RABBITMQ_PASSWORD=admin123

# API Keys
SENTINEL_API_KEY=your-key-here
```

## Common Issues & Solutions

### Issue: "Connection refused to temporal-db"
**Solution**: Ensure Docker services are running
```powershell
docker compose -f docker-compose.local.yml up -d
```

### Issue: "Port 8002 already in use"
**Solution**: Kill existing process or change port
```powershell
# Find process using port
netstat -ano | findstr :8002

# Kill process (replace PID)
taskkill /PID <PID> /F
```

### Issue: "Module not found"
**Solution**: Install dependencies in virtual environment
```powershell
cd ml-vi-service
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Issue: "RabbitMQ consumer not receiving messages"
**Solution**: Check RabbitMQ queues and bindings
1. Open http://localhost:15672
2. Go to **Queues** → Check queue exists
3. Go to **Exchanges** → `data_ingestion` → Check bindings

## Stopping Services

### Stop ML Services (Local)
Press `Ctrl+C` in each terminal running ML services

### Stop Docker Services
```powershell
# Stop but keep data
docker compose -f docker-compose.local.yml stop

# Stop and remove containers (keeps volumes)
docker compose -f docker-compose.local.yml down

# Stop and remove everything including data
docker compose -f docker-compose.local.yml down -v
```

## Switching to Full Docker Mode

When ready to deploy or test full Docker setup:

```powershell
# Stop local ML services (Ctrl+C)

# Stop local Docker setup
docker compose -f docker-compose.local.yml down

# Start full Docker setup
docker compose up -d
```

## Performance Tips

1. **Allocate Docker Resources**
   - Docker Desktop → Settings → Resources
   - Memory: 8GB minimum
   - CPUs: 4+ cores

2. **Use WSL2 Backend** (Windows)
   - Faster file I/O
   - Better performance than Hyper-V

3. **Enable BuildKit**
   ```powershell
   $env:DOCKER_BUILDKIT=1
   ```

## Quick Reference

| Service | Type | Port | URL |
|---------|------|------|-----|
| Temporal DB | Docker | 5435 | postgresql://localhost:5435/temporal_data |
| Analyzed DB | Docker | 5433 | postgresql://localhost:5433/analyzed_results |
| User DB | Docker | 5434 | postgresql://localhost:5434/user_management |
| RabbitMQ | Docker | 5672, 15672 | http://localhost:15672 |
| Backend API | Docker | 3000 | http://localhost:3000 |
| Data Ingestion | Docker | 8001 | http://localhost:8001 |
| ML-VI Service | Local | 8002 | http://localhost:8002 |
| HVSI-ENVI Service | Local | 8003 | http://localhost:8003 |
| Weather-Soil Service | Local | 8004 | http://localhost:8004 |

## Next Steps

1. ✅ Start Docker services
2. ✅ Initialize databases
3. ✅ Start ML services locally
4. ✅ Test data ingestion → RabbitMQ → ML analysis flow
5. 🔄 Develop and debug ML models
6. 🔄 Test with real Sentinel-2 data
7. 🔄 Deploy to production when ready

---

**Status**: Ready for local development 🚀

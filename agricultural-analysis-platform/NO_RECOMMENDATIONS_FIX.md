# 🔴 Recommendations Not Showing - Solution Guide

## Problem Summary

Frontend shows: **"No recent analysis data available for this land parcel"**

### Root Cause
The **ML Analysis Services are not running**, so analysis results are not being generated.

---

## Current Status

### ✅ What's Working
```
Backend API (Port 3000) ✓
  └─ Creates land ✓
  └─ Publishes land.created event ✓

RabbitMQ (Port 5672) ✓
  └─ Message broker running ✓

Data-Ingestion Service (Port 8001) ⏳ (Local dev)
  └─ Listens for land.created ✓
  └─ Fetches data from APIs ✓
  └─ Inserts to temporal_db ✓
  └─ Publishes data.new.all event ✓
```

### ❌ What's Missing
```
ML-VI Service (Port 8002) ✗ NOT RUNNING
  └─ Not listening for data.new.all events
  └─ Not running analysis
  └─ Not inserting results to analyzed_results

Frontend
  └─ Has no data to display ✗
  └─ Shows "No recent analysis" message
```

---

## Database Reality Check

### Current State
```
Temporal Database (Raw Data):
  ✓ 41 NDVI records exist
  ✓ 8 unique lands have data

Analyzed Database (ML Results):
  ❌ Only 4 results exist (from old analysis)
  ❌ Most recent lands have NO analysis results
  
Missing: Lands analyzed today with auto-trigger
```

---

## Solution: Start the ML Services

### Step 1: Open 2 New Terminal Windows

**Terminal A - ML-VI Analysis Service:**
```powershell
cd d:\ApnaKeth\agricultural-analysis-platform\ml-vi-service
python -m app.main
```

**Expected Output:**
```
Loading ML VI model from ...
✓ ML VI model loaded successfully
Initializing RabbitMQ consumer...
✓ RabbitMQ consumer initialized and listening
✓ RabbitMQ consumer started in background thread
ML VI Service started
```

**Terminal B - HVSI-ENVI Service (Optional but recommended):**
```powershell
cd d:\ApnaKeth\agricultural-analysis-platform\hvsi-envi-service
python -m app.main
```

### Step 2: Test the Complete Pipeline

Once services are running, create a new land:

```powershell
# Get token (or reuse existing)
$token = "YOUR_JWT_TOKEN"

# Create a test land
$body = @{
  name = 'ML Test Farm'
  crop_type = 'Rice'
  coordinates = @(
    @(75.8573, 26.9124),
    @(75.8583, 26.9124),
    @(75.8583, 26.9134),
    @(75.8573, 26.9134),
    @(75.8573, 26.9124)
  )
} | ConvertTo-Json -Depth 10

$land = Invoke-RestMethod -Uri http://localhost:3000/api/lands `
  -Method Post -ContentType 'application/json' -Body $body `
  -Headers @{Authorization="Bearer $token"}

$land_id = $land.land_id
Write-Host "✓ Land created: $land_id"
```

### Step 3: Monitor the Pipeline

**Watch these logs in real-time:**

**Terminal A (Backend):**
```
[2025-10-19T...] INFO: ✓ Published message to land.created: {...}
```

**Terminal B (Data-Ingestion - if running locally):**
```
📬 Message received: land_created event
🌾 Triggering data ingestion for land_id: xxx
✓ Data ingestion completed
✓ Published event for land xxx to RabbitMQ
```

**Terminal C (ML-VI):**
```
Received message: { event: "new_data_available", land_id: "xxx", ... }
Starting ML-VI analysis for land_id: xxx
✓ ML-VI analysis completed for land xxx, result_id: yyy
```

### Step 4: Check Results in Database

Once analysis is complete, check:

```powershell
# Check ML results
docker compose exec analyzed-db psql -U postgres -d analyzed_results \
  -c "SELECT land_id, vegetation_health_score, confidence FROM ml_vi_results ORDER BY timestamp DESC LIMIT 5;"
```

**Expected Output:**
```
land_id              | vegetation_health_score | confidence
---------------------|-------------------------|------------
xxx (new land)       | 0.75                    | 0.93
yyy (another new)    | 0.72                    | 0.93
```

### Step 5: Refresh Frontend

1. Go to http://localhost:5173
2. Login with your credentials
3. Click on your new land
4. **Recommendations should now show!** ✅

---

## Complete Data Flow (With ML Services Running)

```
T+0s:   Land created via API
        ↓
T+1s:   Backend publishes land.created → RabbitMQ
        ↓
T+2s:   Data-Ingestion consumer receives event
        ↓
T+3s:   Data fetched from Sentinel-2, Open-Meteo, SoilGrids
        ↓
T+5s:   Data inserted to temporal_db
        ├─ raw_ndvi_data
        ├─ raw_weather_data
        └─ raw_soil_data
        ↓
T+6s:   Data-Ingestion publishes data.new.all → RabbitMQ
        ↓
T+7s:   ML-VI consumer receives event ✓ (NOW WORKING)
        ↓
T+8s:   ML-VI analysis runs ✓ (NOW WORKING)
        ├─ Fetches raw NDVI data
        ├─ Runs ML model
        └─ Calculates scores
        ↓
T+9s:   Results inserted to analyzed_results
        └─ ml_vi_results table
        ↓
T+10s:  Frontend fetches `/api/analysis/:land_id/latest`
        ↓
T+11s:  Recommendations displayed ✓ (NOW WORKING)
```

---

## Why This Works

### Event-Driven Architecture
- Services communicate via RabbitMQ messages
- No direct API calls between services
- Asynchronous processing (non-blocking)
- Scalable: Easy to add more ML models

### Message Flow
```
land.created event:
  • Published by: Backend API
  • Consumed by: Data-Ingestion Service
  • Action: Fetch data

data.new.all event:
  • Published by: Data-Ingestion Service
  • Consumed by: ML-VI, HVSI-ENVI, Weather-Soil services
  • Action: Run analysis
```

---

## Verification Checklist

### ✅ Before Starting ML Services
- [ ] Backend API running on port 3000
- [ ] RabbitMQ running on port 5672
- [ ] Databases running
- [ ] Land can be created successfully

### ✅ After Starting ML Services
- [ ] ML-VI service started and listening
- [ ] New land created
- [ ] Backend logs show land.created published
- [ ] ML-VI logs show message received
- [ ] ML-VI logs show analysis completed
- [ ] Database has new results
- [ ] Frontend shows recommendations

---

## Troubleshooting

### Issue: ML Service won't start
```
Solution:
1. Check Python is installed: python --version
2. Install dependencies: pip install -r requirements.txt
3. Check port 8002 is not in use: netstat -an | findstr 8002
4. Check for syntax errors in code
```

### Issue: ML Service starts but doesn't receive messages
```
Solution:
1. Verify RabbitMQ is running: docker compose ps rabbitmq
2. Check ML service logs for connection errors
3. Verify credentials in config.py match .env
4. Check routing keys are correct:
   docker compose exec rabbitmq rabbitmqctl list_bindings
```

### Issue: Analysis completes but no results in DB
```
Solution:
1. Check analyzed_results database credentials
2. Verify table exists: 
   docker compose exec analyzed-db psql -U postgres -d analyzed_results -c "\dt"
3. Check for SQL errors in ML service logs
4. Manually insert test data to verify DB works
```

### Issue: Frontend still shows "No recent analysis"
```
Solution:
1. Refresh browser (Ctrl+Shift+R)
2. Logout and login again
3. Check API response:
   curl http://localhost:3000/api/analysis/{land_id}/latest
4. Verify land_id matches between frontend and backend
```

---

## Quick Command Reference

```powershell
# Check if services are running
netstat -an | findstr "8002 8001"

# Check RabbitMQ queues
docker compose exec rabbitmq rabbitmqctl list_queues

# Check analysis results
docker compose exec analyzed-db psql -U postgres -d analyzed_results \
  -c "SELECT COUNT(*) FROM ml_vi_results;"

# Check raw data
docker compose exec temporal-db psql -U postgres -d temporal_data \
  -c "SELECT COUNT(*) FROM raw_ndvi_data;"

# View recent errors
docker compose logs ml-vi-analysis --tail 50
```

---

## Summary

**Current Situation:**
- ✅ Auto-trigger pipeline works (land.created → data ingestion)
- ❌ ML analysis doesn't run (ML services not started)
- ❌ No recommendations (no analysis data)

**Fix:**
- Start ML-VI and HVSI-ENVI services
- Create test land
- Watch pipeline execute
- Recommendations appear automatically

**Time to complete:** 5-10 minutes

---

## Next Steps

1. **Start ML Services** (2 terminals)
2. **Create Test Land** (via API or frontend)
3. **Monitor Logs** (watch all services)
4. **Check Database** (verify results inserted)
5. **Refresh Frontend** (see recommendations)

**Then:** Recommendations will show automatically! ✅


# RabbitMQ Event-Driven ML Analysis Implementation

## Overview
Implemented a complete RabbitMQ-based event-driven architecture for triggering ML analysis across all agricultural analysis microservices.

## Architecture

### Message Flow
```
Data Ingestion Service (Publisher)
    ↓
RabbitMQ Exchange (data_ingestion - topic)
    ↓
┌────────────────────────────────────────┐
│  routing_key: "data.new.all"           │
└────────────────────────────────────────┘
    ↓
    ├→ ML-VI Analysis Queue (NDVI data)
    ├→ HVSI-ENVI Analysis Queue (NDVI data)
    └→ Weather-Soil Analysis Queue (Weather/Soil data)
```

### Exchange Configuration
- **Name**: `data_ingestion`
- **Type**: `topic`
- **Durable**: `true`
- **Routing Keys**:
  - `data.new.all` - All data types available
  - `data.new.ndvi` - NDVI data available
  - `data.new.weather` - Weather data available
  - `data.new.soil` - Soil data available

## Components Implemented

### 1. Data Ingestion Service (Publisher)

**File**: `data-ingestion-service/app/utils/rabbitmq.py`
- ✅ RabbitMQ connection manager with automatic reconnection
- ✅ Topic exchange declaration
- ✅ Message publishing with persistent delivery mode
- ✅ Proper error handling and logging

**File**: `data-ingestion-service/app/main.py`
- ✅ RabbitMQ manager initialization on startup
- ✅ Event publishing after successful data ingestion
- ✅ Graceful shutdown with connection cleanup

**Message Format**:
```json
{
  "event": "new_data_available",
  "land_id": "uuid-of-land-parcel",
  "timestamp": "2025-10-19T12:00:00Z",
  "data_types": ["ndvi", "weather", "soil"],
  "source": "real_apis" | "simulated"
}
```

### 2. ML-VI Analysis Service (Consumer)

**File**: `ml-vi-service/app/utils/rabbitmq_consumer.py`
- ✅ Dedicated queue: `ml_vi_analysis_queue`
- ✅ Subscribes to: `data.new.all`, `data.new.ndvi`
- ✅ Background thread consumer (non-blocking)
- ✅ Manual message acknowledgment for reliability
- ✅ Filters for NDVI data availability before processing

**File**: `ml-vi-service/app/main.py`
- ✅ Consumer initialization on startup
- ✅ Async callback for land analysis
- ✅ Automatic analysis trigger on RabbitMQ message

### 3. HVSI-ENVI Analysis Service (Consumer)

**File**: `hvsi-envi-service/app/utils/rabbitmq_consumer.py`
- ✅ Dedicated queue: `hvsi_envi_analysis_queue`
- ✅ Subscribes to: `data.new.all`, `data.new.ndvi`
- ✅ Background thread consumer
- ✅ Manual acknowledgment with error handling

### 4. Weather-Soil Analysis Service (Consumer)

**File**: `weather-soil-service/app/utils/rabbitmq_consumer.py`
- ✅ Dedicated queue: `weather_soil_analysis_queue`
- ✅ Subscribes to: `data.new.all`, `data.new.weather`, `data.new.soil`
- ✅ Filters for weather/soil data availability

## Configuration Updates

### Service Configs
All services now include:
```python
RABBITMQ_HOST: str = "localhost"
RABBITMQ_PORT: int = 5672
RABBITMQ_USER: str = "guest"
RABBITMQ_PASSWORD: str = "guest"
```

### Docker Compose
- ✅ Added RabbitMQ health check
- ✅ All ML services depend on `rabbitmq` with `service_healthy` condition
- ✅ Added `RABBITMQ_USER` and `RABBITMQ_PASSWORD` environment variables
- ✅ Added `restart: unless-stopped` policy
- ✅ RabbitMQ management UI exposed on port 15672

## Features

### Reliability
- **Manual Acknowledgment**: Messages are acknowledged only after successful processing
- **Persistent Messages**: Messages survive RabbitMQ restarts
- **Durable Queues**: Queues survive RabbitMQ restarts
- **QoS Prefetch**: Each service processes one message at a time
- **Automatic Reconnection**: Publishers reconnect if connection drops

### Error Handling
- **Graceful Degradation**: Services continue without RabbitMQ if unavailable
- **Message Rejection**: Failed messages are rejected (not requeued to prevent infinite loops)
- **Comprehensive Logging**: All events logged with ✓/✗ symbols for easy debugging

### Performance
- **Non-blocking Consumers**: Run in background threads, don't block FastAPI
- **Selective Processing**: Services only process relevant data types
- **Connection Pooling**: Heartbeat and timeout configuration for stability

## Testing the Implementation

### 1. Start Services
```bash
docker compose up --build -d
```

### 2. Verify RabbitMQ
```bash
# Access management UI
http://localhost:15672
# Login: guest/guest (or your configured credentials)
```

### 3. Trigger Data Ingestion
```bash
curl -X POST "http://localhost:8001/ingest/{land_id}?use_real_apis=false"
```

### 4. Check RabbitMQ Queues
- Navigate to "Queues" tab in RabbitMQ management UI
- Verify queues: `ml_vi_analysis_queue`, `hvsi_envi_analysis_queue`, `weather_soil_analysis_queue`
- Check message rates and consumer status

### 5. Verify ML Analysis
```bash
# Check ML-VI analysis results
docker logs ml-vi-analysis

# Check HVSI-ENVI analysis results
docker logs hvsi-envi-analysis

# Check Weather-Soil analysis results
docker logs weather-soil-analysis
```

## Environment Variables Required

Add to your `.env` file:
```bash
# RabbitMQ Configuration
RABBITMQ_USER=admin
RABBITMQ_PASSWORD=secure_password_here

# Existing database passwords
TEMPORAL_DB_PASSWORD=temporal_pass_2024
ANALYZED_DB_PASSWORD=analyzed_pass_2024
USER_DB_PASSWORD=user_pass_2024
```

## Workflow Example

1. **Farmer registers land parcel** → Stored in `user_db.land_parcels`
2. **Data ingestion triggered** (manual or scheduled) → `/ingest/{land_id}`
3. **Data fetched** from Sentinel-2, OpenWeather, FAO → Stored in `temporal_db`
4. **RabbitMQ message published** → `routing_key: "data.new.all"`
5. **All ML services receive message** → Check data type filters
6. **ML analysis runs** → Each service processes independently
7. **Results stored** → `analyzed_db.ml_vi_results`, `hvsi_results`, etc.
8. **Backend API serves results** → `/api/analysis/{land_id}/latest`

## Benefits

✅ **Decoupled Architecture**: Data ingestion doesn't wait for ML analysis
✅ **Scalable**: Add more ML services without modifying existing code
✅ **Reliable**: Message persistence and acknowledgment ensure no data loss
✅ **Fault Tolerant**: Services continue if RabbitMQ temporarily unavailable
✅ **Observable**: RabbitMQ management UI provides real-time monitoring
✅ **Testable**: Can publish test messages to verify ML service behavior

## Next Steps

1. ✅ Implement RabbitMQ event-driven architecture
2. 🔄 Test with real Sentinel-2 API data
3. 🔄 Add scheduled data ingestion (cron jobs)
4. 🔄 Implement result aggregation service
5. 🔄 Add dead letter queue for failed messages
6. 🔄 Set up monitoring and alerting (Prometheus + Grafana)

## Troubleshooting

### RabbitMQ Connection Refused
```bash
# Check RabbitMQ is running
docker compose ps rabbitmq

# Check RabbitMQ logs
docker logs rabbitmq

# Restart RabbitMQ
docker compose restart rabbitmq
```

### Messages Not Being Consumed
1. Check consumer is running: `docker logs ml-vi-analysis | grep "Consumer"`
2. Verify queue bindings in RabbitMQ management UI
3. Check routing keys match between publisher and consumer
4. Ensure `data_types` in message includes expected values

### Analysis Not Triggered
1. Verify message published: Check RabbitMQ UI → Exchanges → `data_ingestion`
2. Check consumer logs for errors
3. Verify land has data in temporal database
4. Check callback function for exceptions

---

**Status**: ✅ Complete - RabbitMQ event-driven ML analysis fully implemented
**Date**: October 19, 2025

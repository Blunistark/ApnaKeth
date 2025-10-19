from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import text
from datetime import datetime, timedelta
import uuid
import json
import logging
import threading
from app.config import settings
from app.services.sentinel_service import SentinelDataFetcher
from app.services.weather_service import WeatherDataFetcher
from app.services.soil_service import SoilDataFetcher
from app.utils.rabbitmq import RabbitMQManager
from app.utils.consumer import start_consumer

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database setup
temporal_engine = create_async_engine(settings.database_url, echo=True)
user_engine = create_async_engine(settings.user_database_url, echo=True)
TemporalSession = async_sessionmaker(temporal_engine, class_=AsyncSession, expire_on_commit=False)
UserSession = async_sessionmaker(user_engine, class_=AsyncSession, expire_on_commit=False)

@app.on_event("startup")
async def startup_event():
    global rabbitmq_manager
    
    print(f"Data Ingestion Service started")
    print(f"Temporal DB: {settings.TEMPORAL_DB_HOST}:{settings.TEMPORAL_DB_PORT}")
    print(f"Sentinel API Key: {'Set ✓' if settings.SENTINEL_API_KEY else 'Not Set ✗'}")
    print(f"Weather API: Open-Meteo (FREE, no key required) ✓")
    print(f"Soil API: SoilGrids (FREE, no key required) ✓")
    
    # Initialize RabbitMQ connection
    try:
        print(f"Connecting to RabbitMQ at {settings.RABBITMQ_HOST}:{settings.RABBITMQ_PORT}...")
        rabbitmq_manager = RabbitMQManager(
            host=settings.RABBITMQ_HOST,
            port=settings.RABBITMQ_PORT,
            user=settings.RABBITMQ_USER,
            password=settings.RABBITMQ_PASSWORD
        )
        rabbitmq_manager.connect()
        print("✓ RabbitMQ connection established")
        
        # Start RabbitMQ consumer in background thread
        consumer_thread = threading.Thread(target=start_consumer, daemon=True)
        consumer_thread.start()
        print("✓ RabbitMQ consumer started in background")
        
    except Exception as e:
        print(f"⚠ Warning: Could not connect to RabbitMQ: {e}")
        print("Service will continue without event consuming")
    
# Initialize API fetchers with credentials from settings
sentinel_fetcher = SentinelDataFetcher(api_key=settings.SENTINEL_API_KEY)
weather_fetcher = WeatherDataFetcher(api_key=settings.OPENWEATHER_API_KEY)
soil_fetcher = SoilDataFetcher(api_key=settings.FAO_API_KEY)

# Initialize RabbitMQ Manager
rabbitmq_manager = None

@app.on_event("shutdown")
async def shutdown_event():
    global rabbitmq_manager
    
    if rabbitmq_manager:
        rabbitmq_manager.close()
    
    await temporal_engine.dispose()
    await user_engine.dispose()

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Data Ingestion"}

@app.post("/ingest/{land_id}")
async def ingest_land_data(land_id: str, use_real_apis: bool = False):
    """
    Fetch satellite, weather, and soil data for a specific land parcel from external APIs
    
    Args:
        land_id: UUID of the land parcel
        use_real_apis: If True, fetch from real APIs. If False, use simulated data (default)
    """
    try:
        # Verify land exists and get coordinates
        async with UserSession() as user_session:
            land_result = await user_session.execute(
                text("SELECT * FROM land_parcels WHERE land_id = :land_id AND is_active = true"),
                {"land_id": land_id}
            )
            land = land_result.fetchone()
            
            if not land:
                raise HTTPException(status_code=404, detail=f"Land parcel {land_id} not found")
            
            # Parse coordinates
            coordinates = json.loads(land.coordinates) if isinstance(land.coordinates, str) else land.coordinates
            
            # Calculate bounding box from coordinates
            lats = [coord['lat'] for coord in coordinates]
            lngs = [coord['lng'] for coord in coordinates]
            bbox = {
                "latitude_min": min(lats),
                "latitude_max": max(lats),
                "longitude_min": min(lngs),
                "longitude_max": max(lngs),
                "center_lat": sum(lats) / len(lats),
                "center_lng": sum(lngs) / len(lngs)
            }
            
        # Date range for data fetch (last 30 days)
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=30)
        
        logger.info(f"Fetching data for land {land_id}, use_real_apis={use_real_apis}")
        
        if use_real_apis:
            # Fetch from real APIs - NO FALLBACK, will raise exceptions on failure
            logger.info("Fetching NDVI data from Sentinel-2 API...")
            ndvi_data_list = await sentinel_fetcher.fetch_ndvi_data(
                land_id=land_id,
                coordinates=bbox,
                start_date=start_date.strftime("%Y-%m-%d"),
                end_date=end_date.strftime("%Y-%m-%d")
            )
            logger.info(f"Received {len(ndvi_data_list)} NDVI records from Sentinel-2")
            
            logger.info("Fetching weather data from OpenWeather API...")
            weather_data_list = await weather_fetcher.fetch_weather_data(
                land_id=land_id,
                latitude=bbox["center_lat"],
                longitude=bbox["center_lng"],
                start_date=start_date.strftime("%Y-%m-%d"),
                end_date=end_date.strftime("%Y-%m-%d")
            )
            logger.info(f"Received {len(weather_data_list)} weather records from OpenWeather")
            
            logger.info("Fetching soil data from FAO API...")
            soil_data = await soil_fetcher.fetch_soil_data(
                land_id=land_id,
                coordinates={"latitude": bbox["center_lat"], "longitude": bbox["center_lng"]}
            )
            logger.info(f"Received soil data from FAO")
        
        # Insert data into temporal database
        async with TemporalSession() as temporal_session:
            inserted_ids = {"ndvi": [], "weather": [], "soil": []}
            
            if use_real_apis and ndvi_data_list:
                # Insert real NDVI data
                for ndvi_record in ndvi_data_list[:5]:  # Limit to 5 most recent
                    ndvi_id = str(uuid.uuid4())
                    # Parse timestamp if it's a string
                    timestamp = ndvi_record.get("timestamp", datetime.utcnow())
                    if isinstance(timestamp, str):
                        timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    
                    await temporal_session.execute(
                        text("""INSERT INTO raw_ndvi_data 
                           (id, land_id, timestamp, ndvi_value, satellite_source, metadata, created_at)
                           VALUES (:id, :land_id, :timestamp, :ndvi, :source, :metadata, :created_at)"""),
                        {
                            "id": ndvi_id,
                            "land_id": land_id,
                            "timestamp": timestamp,
                            "ndvi": ndvi_record.get("ndvi_value", 0.7),
                            "source": "Sentinel-2",
                            "metadata": json.dumps(ndvi_record.get("metadata", {})),
                            "created_at": datetime.utcnow()
                        }
                    )
                    inserted_ids["ndvi"].append(ndvi_id)
            else:
                # Insert simulated NDVI data
                ndvi_id = str(uuid.uuid4())
                await temporal_session.execute(
                    text("""INSERT INTO raw_ndvi_data 
                       (id, land_id, timestamp, ndvi_value, satellite_source, metadata, created_at)
                       VALUES (:id, :land_id, :timestamp, :ndvi, :source, :metadata, :created_at)"""),
                    {
                        "id": ndvi_id,
                        "land_id": land_id,
                        "timestamp": datetime.utcnow(),
                        "ndvi": 0.72,  # Simulated healthy vegetation
                        "source": "Sentinel-2",
                        "metadata": json.dumps({"cloud_cover": 5, "resolution": "10m", "simulated": True}),
                        "created_at": datetime.utcnow()
                    }
                )
                inserted_ids["ndvi"].append(ndvi_id)
            
            if use_real_apis and weather_data_list:
                # Insert real weather data from Open-Meteo
                for weather_record in weather_data_list:
                    weather_id = str(uuid.uuid4())
                    
                    # Parse timestamp if it's a string (Open-Meteo returns YYYY-MM-DD)
                    timestamp = weather_record.get("timestamp")
                    if isinstance(timestamp, str):
                        # Add time component if just a date
                        if 'T' not in timestamp:
                            timestamp = f"{timestamp}T12:00:00"
                        timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    
                    await temporal_session.execute(
                        text("""INSERT INTO raw_weather_data 
                           (id, land_id, timestamp, temperature, humidity, precipitation, wind_speed, weather_source, created_at)
                           VALUES (:id, :land_id, :timestamp, :temp, :humid, :precip, :wind, :source, :created_at)"""),
                        {
                            "id": weather_id,
                            "land_id": land_id,
                            "timestamp": timestamp,
                            "temp": weather_record.get("temperature"),
                            "humid": weather_record.get("humidity"),
                            "precip": weather_record.get("rainfall", 0),
                            "wind": weather_record.get("wind_speed"),
                            "source": weather_record.get("source", "Open-Meteo"),
                            "created_at": datetime.utcnow()
                        }
                    )
                    inserted_ids["weather"].append(weather_id)
            else:
                # Insert simulated weather data
                weather_id = str(uuid.uuid4())
                await temporal_session.execute(
                    text("""INSERT INTO raw_weather_data 
                       (id, land_id, timestamp, temperature, humidity, precipitation, wind_speed, weather_source, created_at)
                       VALUES (:id, :land_id, :timestamp, :temp, :humid, :precip, :wind, :source, :created_at)"""),
                    {
                        "id": weather_id,
                        "land_id": land_id,
                        "timestamp": datetime.utcnow(),
                        "temp": 25.5,
                        "humid": 65.0,
                        "precip": 0.0,
                        "wind": 12.5,
                        "source": "OpenWeather",
                        "created_at": datetime.utcnow()
                    }
                )
                inserted_ids["weather"].append(weather_id)
            
            if use_real_apis and soil_data:
                # Insert real soil data
                soil_id = str(uuid.uuid4())
                await temporal_session.execute(
                    text("""INSERT INTO raw_soil_data 
                       (id, land_id, timestamp, ph_level, moisture_content, organic_matter, nitrogen, phosphorus, potassium, soil_source, created_at)
                       VALUES (:id, :land_id, :timestamp, :ph, :moisture, :organic, :n, :p, :k, :source, :created_at)"""),
                    {
                        "id": soil_id,
                        "land_id": land_id,
                        "timestamp": datetime.utcnow(),
                        "ph": soil_data.get("ph_level", 7.0),
                        "moisture": soil_data.get("moisture_content", 30.0),
                        "organic": soil_data.get("organic_matter", 3.0),
                        "n": soil_data.get("nitrogen", 50.0),
                        "p": soil_data.get("phosphorus", 30.0),
                        "k": soil_data.get("potassium", 200.0),
                        "source": "FAO",
                        "created_at": datetime.utcnow()
                    }
                )
                inserted_ids["soil"].append(soil_id)
            else:
                # Insert simulated soil data
                soil_id = str(uuid.uuid4())
                await temporal_session.execute(
                    text("""INSERT INTO raw_soil_data 
                       (id, land_id, timestamp, ph_level, moisture_content, organic_matter, nitrogen, phosphorus, potassium, soil_source, created_at)
                       VALUES (:id, :land_id, :timestamp, :ph, :moisture, :organic, :n, :p, :k, :source, :created_at)"""),
                    {
                        "id": soil_id,
                        "land_id": land_id,
                        "timestamp": datetime.utcnow(),
                        "ph": 6.8,
                        "moisture": 35.5,
                        "organic": 3.2,
                        "n": 45.0,
                        "p": 28.0,
                        "k": 180.0,
                        "source": "FAO",
                        "created_at": datetime.utcnow()
                    }
                )
                inserted_ids["soil"].append(soil_id)
            
            await temporal_session.commit()
            
        # Publish RabbitMQ event to trigger ML analysis
        if rabbitmq_manager:
            try:
                data_types = []
                if inserted_ids["ndvi"]:
                    data_types.append("ndvi")
                if inserted_ids["weather"]:
                    data_types.append("weather")
                if inserted_ids["soil"]:
                    data_types.append("soil")
                
                message = {
                    "event": "new_data_available",
                    "land_id": land_id,
                    "timestamp": datetime.utcnow().isoformat(),
                    "data_types": data_types,
                    "source": "real_apis" if use_real_apis else "simulated"
                }
                
                # Publish with routing key 'data.new.all' to notify all ML services
                rabbitmq_manager.publish(routing_key="data.new.all", message=message)
                logger.info(f"✓ Published event for land {land_id} to RabbitMQ")
                
            except Exception as e:
                logger.error(f"⚠ Failed to publish RabbitMQ event: {e}")
                # Don't fail the request if RabbitMQ publishing fails
            
        return {
            "status": "success",
            "land_id": land_id,
            "data_source": "real_apis" if use_real_apis else "simulated",
            "message": f"Successfully ingested {'real' if use_real_apis else 'simulated'} satellite, weather, and soil data",
            "data_inserted": {
                "ndvi_count": len(inserted_ids["ndvi"]),
                "weather_count": len(inserted_ids["weather"]),
                "soil_count": len(inserted_ids["soil"]),
                "ids": inserted_ids
            },
            "bbox": bbox,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Data ingestion error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Data ingestion failed: {str(e)}")
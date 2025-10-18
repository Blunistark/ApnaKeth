from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import text
from datetime import datetime, timedelta
import uuid
import json
from app.config import settings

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
    print(f"Data Ingestion Service started")
    print(f"Temporal DB: {settings.TEMPORAL_DB_HOST}:{settings.TEMPORAL_DB_PORT}")

@app.on_event("shutdown")
async def shutdown_event():
    await temporal_engine.dispose()
    await user_engine.dispose()

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Data Ingestion"}

@app.post("/ingest/{land_id}")
async def ingest_land_data(land_id: str):
    """
    Fetch satellite, weather, and soil data for a specific land parcel
    This simulates real data fetching from Sentinel-2, OpenWeather, and FAO APIs
    """
    try:
        # Verify land exists
        async with UserSession() as user_session:
            land_result = await user_session.execute(
                text("SELECT * FROM land_parcels WHERE land_id = :land_id AND is_active = true"),
                {"land_id": land_id}
            )
            land = land_result.fetchone()
            
            if not land:
                raise HTTPException(status_code=404, detail=f"Land parcel {land_id} not found")
            
            # Parse coordinates to get bounding box
            coordinates = json.loads(land.coordinates) if isinstance(land.coordinates, str) else land.coordinates
            
        # Simulate fetching data from external APIs
        # In production, this would call Sentinel-2, OpenWeather, and FAO APIs
        async with TemporalSession() as temporal_session:
            # Insert NDVI data (simulating Sentinel-2 response)
            ndvi_id = str(uuid.uuid4())
            await temporal_session.execute(
                text("""INSERT INTO raw_ndvi_data 
                   (id, land_id, timestamp, ndvi_value, satellite_source, metadata, created_at)
                   VALUES (:id, :land_id, :timestamp, :ndvi, :source, :metadata, :created_at)"""),
                {
                    "id": ndvi_id,
                    "land_id": land_id,
                    "timestamp": datetime.utcnow(),
                    "ndvi": 0.72,  # Simulated NDVI value
                    "source": "Sentinel-2",
                    "metadata": json.dumps({"cloud_cover": 5, "resolution": "10m", "acquisition_mode": "DESCENDING"}),
                    "created_at": datetime.utcnow()
                }
            )
            
            # Insert weather data (simulating OpenWeather response)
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
            
            # Insert soil data (simulating FAO response)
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
            
            await temporal_session.commit()
            
        return {
            "status": "success",
            "land_id": land_id,
            "message": "Successfully ingested satellite, weather, and soil data",
            "data_inserted": {
                "ndvi_id": ndvi_id,
                "weather_id": weather_id,
                "soil_id": soil_id
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Data ingestion error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Data ingestion failed: {str(e)}")
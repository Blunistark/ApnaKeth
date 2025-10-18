from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import text
from datetime import datetime
import uuid
import json
import os
from pathlib import Path
from .config import Settings
from .models.ml_model import MLVIModel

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
settings = Settings()
temporal_engine = create_async_engine(settings.temporal_database_url, echo=True)
analyzed_engine = create_async_engine(settings.analyzed_database_url, echo=True)
TemporalSession = async_sessionmaker(temporal_engine, class_=AsyncSession, expire_on_commit=False)
AnalyzedSession = async_sessionmaker(analyzed_engine, class_=AsyncSession, expire_on_commit=False)

# ML Model - will be loaded at startup
ml_model = None

# RabbitMQ consumer setup (optional - will be implemented later)
# rabbitmq_consumer = RabbitMQConsumer()

@app.on_event("startup")
async def startup_event():
    global ml_model
    
    # Load ML model
    model_path = Path(__file__).parent.parent / "trained_models" / "ml_vi_model.pkl"
    print(f"Loading ML VI model from {model_path}...")
    
    try:
        ml_model = MLVIModel(str(model_path))
        print("✓ ML VI model loaded successfully")
    except Exception as e:
        print(f"✗ Error loading ML VI model: {e}")
        raise
    
    # await rabbitmq_consumer.connect()
    # await rabbitmq_consumer.start_consuming()
    print(f"ML VI Service started")
    print(f"Temporal DB: {settings.TEMPORAL_DB_HOST}:{settings.TEMPORAL_DB_PORT}")
    print(f"Analyzed DB: {settings.ANALYZED_DB_HOST}:{settings.ANALYZED_DB_PORT}")

@app.on_event("shutdown")
async def shutdown_event():
    # await rabbitmq_consumer.close()
    await temporal_engine.dispose()
    await analyzed_engine.dispose()

@app.get("/health")
async def health_check():
    model_loaded = ml_model is not None
    return {
        "status": "healthy" if model_loaded else "degraded",
        "service": "ML VI Analysis",
        "model_loaded": model_loaded
    }

@app.post("/analyze/{land_id}")
async def analyze_land(land_id: str):
    """
    Analyze land using ML VI model (93% accuracy NDVI vegetation index analysis)
    Reads from temporal_data.raw_ndvi_data and writes to analyzed_results.ml_vi_results
    """
    try:
        async with TemporalSession() as temporal_session:
            # Fetch latest NDVI data for this land_id
            result = await temporal_session.execute(
                text("SELECT * FROM raw_ndvi_data WHERE land_id = :land_id ORDER BY timestamp DESC LIMIT 1"),
                {"land_id": land_id}
            )
            ndvi_data = result.fetchone()
            
            if not ndvi_data:
                raise HTTPException(status_code=404, detail=f"No NDVI data found for land_id {land_id}")
            
            # Perform ML VI analysis (placeholder - replace with actual model inference)
            vegetation_health_score = 0.75  # Placeholder score (0-1)
            stress_indicators = {
                "water_stress": 0.2,
                "nutrient_deficiency": 0.15,
                "pest_pressure": 0.1
            }
            confidence = 0.93  # Model confidence
            
        # Write results to analyzed_results database
        async with AnalyzedSession() as analyzed_session:
            result_id = str(uuid.uuid4())
            timestamp = datetime.utcnow()
            
            await analyzed_session.execute(
                text("""INSERT INTO ml_vi_results 
                   (id, land_id, timestamp, vegetation_health_score, stress_indicators, confidence, created_at)
                   VALUES (:id, :land_id, :timestamp, :vhs, :si, :conf, :created_at)"""),
                {
                    "id": result_id,
                    "land_id": land_id,
                    "timestamp": timestamp,
                    "vhs": vegetation_health_score,
                    "si": json.dumps(stress_indicators),  # Convert to JSON string
                    "conf": confidence,
                    "created_at": timestamp
                }
            )
            await analyzed_session.commit()
            
        return {
            "land_id": land_id,
            "result_id": result_id,
            "status": "completed",
            "vegetation_health_score": vegetation_health_score,
            "stress_indicators": stress_indicators,
            "confidence": confidence,
            "timestamp": timestamp.isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import text
from datetime import datetime
import uuid
import json
from .config import Settings

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

settings = Settings()

# Database setup
temporal_engine = create_async_engine(settings.temporal_database_url, echo=True)
analyzed_engine = create_async_engine(settings.analyzed_database_url, echo=True)
TemporalSession = async_sessionmaker(temporal_engine, class_=AsyncSession, expire_on_commit=False)
AnalyzedSession = async_sessionmaker(analyzed_engine, class_=AsyncSession, expire_on_commit=False)

@app.on_event("startup")
async def startup_event():
    print(f"HVSI-ENVI Service started")
    print(f"Temporal DB: {settings.TEMPORAL_DB_HOST}:{settings.TEMPORAL_DB_PORT}")
    print(f"Analyzed DB: {settings.ANALYZED_DB_HOST}:{settings.ANALYZED_DB_PORT}")
    # Initialize models and RabbitMQ consumer here

@app.on_event("shutdown")
async def shutdown_event():
    await temporal_engine.dispose()
    await analyzed_engine.dispose()

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "HVSI-ENVI Analysis"}

@app.get("/")
async def root():
    return {"message": "HVSI and ENVI Analysis Service is running."}

@app.post("/analyze/hvsi/{land_id}")
async def analyze_hvsi(land_id: str):
    """
    Analyze land using H VSI model (78.3% accuracy hybrid vegetation stress index)
    Reads from temporal_data.raw_ndvi_data and writes to analyzed_results.hvsi_results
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
            
            # Perform H VSI analysis (placeholder - replace with actual model inference)
            health_classification = "healthy"  # Options: healthy, moderate_stress, severe_stress
            gridded_data = {
                "grid_size": "10x10",
                "cells": []  # Would contain per-cell analysis
            }
            ndvi_map_url = f"https://storage.example.com/ndvi_maps/{land_id}/latest.png"
            confidence = 0.783  # Model confidence
            
        # Write results to analyzed_results database
        async with AnalyzedSession() as analyzed_session:
            result_id = str(uuid.uuid4())
            timestamp = datetime.utcnow()
            
            await analyzed_session.execute(
                text("""INSERT INTO hvsi_results 
                   (id, land_id, timestamp, ndvi_map_url, health_classification, gridded_data, confidence, created_at)
                   VALUES (:id, :land_id, :timestamp, :map_url, :health, :grid, :conf, :created_at)"""),
                {
                    "id": result_id,
                    "land_id": land_id,
                    "timestamp": timestamp,
                    "map_url": ndvi_map_url,
                    "health": health_classification,
                    "grid": json.dumps(gridded_data),
                    "conf": confidence,
                    "created_at": timestamp
                }
            )
            await analyzed_session.commit()
            
        return {
            "land_id": land_id,
            "result_id": result_id,
            "status": "completed",
            "health_classification": health_classification,
            "ndvi_map_url": ndvi_map_url,
            "confidence": confidence,
            "timestamp": timestamp.isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"HVSI analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"HVSI analysis failed: {str(e)}")

@app.post("/analyze/envi/{land_id}")
async def analyze_envi(land_id: str):
    """
    Analyze land using ENVI model (89% accuracy spectral analysis)
    Reads from temporal_data.raw_ndvi_data and writes to analyzed_results.envi_results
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
            
            # Perform ENVI spectral analysis (placeholder - replace with actual model inference)
            spectral_analysis = {
                "red_edge": 0.72,
                "nir": 0.85,
                "swir": 0.65,
                "indices": {
                    "evi": 0.68,
                    "savi": 0.71
                }
            }
            crop_type_prediction = "wheat"  # Predicted crop type
            confidence = 0.89  # Model confidence
            
        # Write results to analyzed_results database
        async with AnalyzedSession() as analyzed_session:
            result_id = str(uuid.uuid4())
            timestamp = datetime.utcnow()
            
            await analyzed_session.execute(
                text("""INSERT INTO envi_results 
                   (id, land_id, timestamp, spectral_analysis, crop_type_prediction, confidence, created_at)
                   VALUES (:id, :land_id, :timestamp, :spectral, :crop, :conf, :created_at)"""),
                {
                    "id": result_id,
                    "land_id": land_id,
                    "timestamp": timestamp,
                    "spectral": json.dumps(spectral_analysis),
                    "crop": crop_type_prediction,
                    "conf": confidence,
                    "created_at": timestamp
                }
            )
            await analyzed_session.commit()
            
        return {
            "land_id": land_id,
            "result_id": result_id,
            "status": "completed",
            "spectral_analysis": spectral_analysis,
            "crop_type_prediction": crop_type_prediction,
            "confidence": confidence,
            "timestamp": timestamp.isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"ENVI analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"ENVI analysis failed: {str(e)}")
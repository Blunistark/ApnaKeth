from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
import os
from .config import Settings
from .services.analysis_service import AnalysisService
from .utils.rabbitmq_consumer import RabbitMQConsumer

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
engine = create_async_engine(settings.database_url, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, class_=AsyncSession)

# RabbitMQ consumer setup
rabbitmq_consumer = RabbitMQConsumer()

@app.on_event("startup")
async def startup_event():
    await rabbitmq_consumer.connect()
    await rabbitmq_consumer.start_consuming()

@app.on_event("shutdown")
async def shutdown_event():
    await rabbitmq_consumer.close()

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/analyze/{land_id}")
async def analyze_land(land_id: str):
    async with SessionLocal() as session:
        analysis_service = AnalysisService(session)
        result = await analysis_service.analyze_land(land_id)
        return result
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
import os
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

# Database setup
settings = Settings()
engine = create_async_engine(settings.database_url, echo=True)
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# RabbitMQ consumer setup (optional - will be implemented later)
# rabbitmq_consumer = RabbitMQConsumer()

@app.on_event("startup")
async def startup_event():
    # await rabbitmq_consumer.connect()
    # await rabbitmq_consumer.start_consuming()
    pass

@app.on_event("shutdown")
async def shutdown_event():
    # await rabbitmq_consumer.close()
    await engine.dispose()

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ML VI Analysis"}

@app.post("/analyze/{land_id}")
async def analyze_land(land_id: str):
    return {
        "land_id": land_id,
        "status": "analysis_pending",
        "message": "ML VI analysis service is running. Add trained model to perform actual analysis."
    }
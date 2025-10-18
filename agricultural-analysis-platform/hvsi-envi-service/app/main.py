from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.services.analysis_service import AnalysisService
from app.utils.rabbitmq_consumer import RabbitMQConsumer

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RabbitMQ consumer
rabbitmq_consumer = RabbitMQConsumer()

@app.on_event("startup")
async def startup_event():
    await rabbitmq_consumer.connect()
    await AnalysisService.initialize()

@app.on_event("shutdown")
async def shutdown_event():
    await rabbitmq_consumer.disconnect()

@app.get("/")
async def root():
    return {"message": "HVSI and ENVI Analysis Service is running."}
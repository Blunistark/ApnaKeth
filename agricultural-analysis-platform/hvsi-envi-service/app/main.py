from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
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

@app.on_event("startup")
async def startup_event():
    # Initialize models and RabbitMQ consumer here
    pass

@app.on_event("shutdown")
async def shutdown_event():
    # Cleanup connections
    pass

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "HVSI-ENVI Analysis"}

@app.get("/")
async def root():
    return {"message": "HVSI and ENVI Analysis Service is running."}

@app.post("/analyze/{land_id}")
async def analyze_land(land_id: str):
    return {
        "land_id": land_id,
        "status": "analysis_pending",
        "message": "HVSI-ENVI analysis service is running. Add trained models to perform actual analysis."
    }
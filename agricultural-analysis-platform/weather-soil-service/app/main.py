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
async def startup():
    # Initialize database and models here
    pass

@app.on_event("shutdown")
async def shutdown():
    # Cleanup connections
    pass

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Weather-Soil Analysis"}

@app.get("/")
async def root():
    return {"message": "Welcome to the Weather and Soil Analysis Service"}

@app.post("/analyze/{land_id}")
async def analyze_land(land_id: str):
    return {
        "land_id": land_id,
        "status": "analysis_pending",
        "message": "Weather-Soil analysis service is running. Add trained models to perform actual analysis."
    }
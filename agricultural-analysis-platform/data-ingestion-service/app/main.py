from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db
from app.tasks.data_fetcher import fetch_all_land_data

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    await init_db()
    # Schedule the background task to fetch data every 6 hours
    fetch_all_land_data()

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Additional routes can be defined here as needed.
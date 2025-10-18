from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.schemas import AnalysisRequest, AnalysisResponse
from app.models.hvsi_model import HVSIModel
from app.models.envi_model import ENVIModel

router = APIRouter()

hvsi_model = HVSIModel()
envi_model = ENVIModel()

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_land(data: AnalysisRequest, db: AsyncSession = Depends(get_db)):
    # Fetch data from the database based on land_id
    # Perform HVSI analysis
    hvsi_results = hvsi_model.predict(data)

    # Perform ENVI analysis
    envi_results = envi_model.predict(data)

    # Combine results and return
    return AnalysisResponse(hvsi_results=hvsi_results, envi_results=envi_results)
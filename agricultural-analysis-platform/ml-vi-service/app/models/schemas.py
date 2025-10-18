from pydantic import BaseModel
from typing import List, Optional

class NDVIData(BaseModel):
    land_id: str
    timestamp: str
    ndvi_value: float

class AnalysisResult(BaseModel):
    land_id: str
    timestamp: str
    vegetation_health_score: float
    stress_indicators: dict
    confidence: float

class AnalysisRequest(BaseModel):
    land_id: str
    start_date: str
    end_date: str

class AnalysisResponse(BaseModel):
    land_id: str
    latest_results: List[AnalysisResult]
    historical_results: List[AnalysisResult]
    recommendations: Optional[str] = None
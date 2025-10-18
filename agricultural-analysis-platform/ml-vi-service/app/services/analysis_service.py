from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.ml_model import MLVIModel
from app.database import get_async_session
from app.models.schemas import AnalysisResult
import logging

logger = logging.getLogger(__name__)

class AnalysisService:
    def __init__(self):
        self.model = MLVIModel()
    
    async def analyze_land(self, land_id: str) -> AnalysisResult:
        async with get_async_session() as session:
            try:
                # Query for NDVI data for the last 30 days
                result = await session.execute(
                    select(RawNDVIData)
                    .where(RawNDVIData.land_id == land_id)
                    .where(RawNDVIData.timestamp > datetime.now() - timedelta(days=30))
                )
                ndvi_data = result.scalars().all()

                if not ndvi_data:
                    logger.warning(f"No NDVI data found for land_id: {land_id}")
                    return None

                # Preprocess data
                processed_data = self.preprocess_data(ndvi_data)

                # Make predictions
                vegetation_health_score, stress_indicators = self.model.predict(processed_data)

                # Create analysis result
                analysis_result = AnalysisResult(
                    land_id=land_id,
                    timestamp=datetime.now(),
                    vegetation_health_score=vegetation_health_score,
                    stress_indicators=stress_indicators
                )

                # Log completion
                logger.info(f"Analysis completed for land_id: {land_id}")
                return analysis_result

            except Exception as e:
                logger.error(f"Error analyzing land_id {land_id}: {str(e)}")
                return None

    def preprocess_data(self, ndvi_data):
        # Implement preprocessing logic here
        return ndvi_data  # Placeholder for actual preprocessing logic
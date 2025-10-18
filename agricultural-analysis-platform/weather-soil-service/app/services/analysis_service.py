from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from models.bilstm_model import BiLSTMModel
from models.fcnn_model import FCNNModel
from utils.rabbitmq import RabbitMQManager
import logging

logger = logging.getLogger(__name__)

class AnalysisService:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
        self.bilstm_model = BiLSTMModel()
        self.fcnn_model = FCNNModel()
        self.rabbitmq_manager = RabbitMQManager()

    async def analyze_land(self, land_id: str):
        try:
            # Fetch soil and weather data for the land_id
            soil_data = await self.fetch_soil_data(land_id)
            weather_data = await self.fetch_weather_data(land_id)

            # Perform analysis using the models
            soil_analysis_results = self.bilstm_model.predict(soil_data)
            weather_analysis_results = self.fcnn_model.predict(weather_data)

            # Prepare results for storage
            results = {
                "land_id": land_id,
                "soil_analysis": soil_analysis_results,
                "weather_analysis": weather_analysis_results
            }

            # Publish results to RabbitMQ
            await self.rabbitmq_manager.publish("data_analysis", results)

            logger.info(f"Analysis completed for land_id: {land_id}")

        except Exception as e:
            logger.error(f"Error analyzing land_id {land_id}: {e}")

    async def fetch_soil_data(self, land_id: str):
        # Placeholder for fetching soil data from the database
        result = await self.db_session.execute(
            select(SoilData).where(SoilData.land_id == land_id)
        )
        return result.scalars().all()

    async def fetch_weather_data(self, land_id: str):
        # Placeholder for fetching weather data from the database
        result = await self.db_session.execute(
            select(WeatherData).where(WeatherData.land_id == land_id)
        )
        return result.scalars().all()
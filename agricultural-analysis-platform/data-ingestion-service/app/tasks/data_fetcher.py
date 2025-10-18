from datetime import datetime, timedelta
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_async_session
from app.services.sentinel_service import SentinelDataFetcher
from app.services.weather_service import WeatherDataFetcher
from app.services.soil_service import SoilDataFetcher
from app.utils.rabbitmq import RabbitMQManager
import logging

logger = logging.getLogger(__name__)

async def fetch_all_land_data():
    async with get_async_session() as session:
        # Query to get all active land parcels
        land_parcels = await session.execute("SELECT land_id, coordinates FROM land_parcels WHERE is_active = true")
        land_parcels = land_parcels.scalars().all()

        for land in land_parcels:
            land_id = land.land_id
            coordinates = land.coordinates

            try:
                # Fetch NDVI data
                sentinel_fetcher = SentinelDataFetcher()
                ndvi_data = await sentinel_fetcher.fetch_ndvi_data(land_id, coordinates, (datetime.now() - timedelta(days=30)).isoformat(), datetime.now().isoformat())

                # Fetch Weather data
                weather_fetcher = WeatherDataFetcher()
                weather_data = await weather_fetcher.fetch_weather_data(land_id, coordinates[0]['lat'], coordinates[0]['lng'], (datetime.now() - timedelta(days=30)).isoformat(), datetime.now().isoformat())

                # Fetch Soil data
                soil_fetcher = SoilDataFetcher()
                soil_data = await soil_fetcher.fetch_soil_data(land_id, coordinates)

                # Insert fetched data into temporal_db tables
                # (Assuming insert functions are defined elsewhere)
                await insert_ndvi_data(session, land_id, ndvi_data)
                await insert_weather_data(session, land_id, weather_data)
                await insert_soil_data(session, land_id, soil_data)

                # Publish RabbitMQ message
                rabbitmq = RabbitMQManager()
                await rabbitmq.publish_message({
                    "event": "new_data_available",
                    "land_id": land_id,
                    "timestamp": datetime.now().isoformat(),
                    "data_types": ["ndvi", "weather", "soil"]
                })

            except Exception as e:
                logger.error(f"Error fetching data for land_id {land_id}: {e}")

async def insert_ndvi_data(session: AsyncSession, land_id: str, ndvi_data: list):
    # Function to insert NDVI data into the database
    pass  # Implementation goes here

async def insert_weather_data(session: AsyncSession, land_id: str, weather_data: list):
    # Function to insert weather data into the database
    pass  # Implementation goes here

async def insert_soil_data(session: AsyncSession, land_id: str, soil_data: dict):
    # Function to insert soil data into the database
    pass  # Implementation goes here

# Schedule the fetch_all_land_data function to run every 6 hours
async def schedule_data_fetching():
    while True:
        await fetch_all_land_data()
        await asyncio.sleep(21600)  # Sleep for 6 hours

# Entry point for the background task
if __name__ == "__main__":
    asyncio.run(schedule_data_fetching())
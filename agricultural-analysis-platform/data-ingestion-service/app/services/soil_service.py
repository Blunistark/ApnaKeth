from typing import Dict, Any
import httpx
import logging

class SoilDataFetcher:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.fao.org/soil"
        self.logger = logging.getLogger(__name__)

    async def fetch_soil_data(self, land_id: str, coordinates: Dict[str, Any]) -> Dict[str, Any]:
        try:
            response = await httpx.get(
                f"{self.base_url}/data",
                params={
                    "lat": coordinates["latitude"],
                    "lon": coordinates["longitude"],
                    "api_key": self.api_key
                }
            )
            response.raise_for_status()
            soil_data = response.json()
            return self.process_soil_data(soil_data)
        except httpx.HTTPStatusError as e:
            self.logger.error(f"HTTP error occurred: {e.response.status_code} - {e.response.text}")
            return {}
        except Exception as e:
            self.logger.error(f"An error occurred while fetching soil data: {str(e)}")
            return {}

    def process_soil_data(self, soil_data: Dict[str, Any]) -> Dict[str, Any]:
        # Process and extract relevant soil data
        processed_data = {
            "moisture": soil_data.get("moisture"),
            "ph": soil_data.get("ph"),
            "nitrogen": soil_data.get("nitrogen"),
            "phosphorus": soil_data.get("phosphorus"),
            "potassium": soil_data.get("potassium"),
        }
        return processed_data
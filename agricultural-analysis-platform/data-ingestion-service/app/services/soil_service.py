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
            async with httpx.AsyncClient() as client:
                response = await client.get(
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
        # Process and extract relevant soil data with correct field names
        processed_data = {
            "ph_level": soil_data.get("ph", soil_data.get("pH", 7.0)),
            "moisture_content": soil_data.get("moisture", soil_data.get("moisture_content", 30.0)),
            "organic_matter": soil_data.get("organic_matter", soil_data.get("organicMatter", 3.0)),
            "nitrogen": soil_data.get("nitrogen", soil_data.get("N", 50.0)),
            "phosphorus": soil_data.get("phosphorus", soil_data.get("P", 30.0)),
            "potassium": soil_data.get("potassium", soil_data.get("K", 200.0)),
        }
        return processed_data
from typing import List, Dict
import httpx
import logging
import os

class SentinelDataFetcher:
    def __init__(self):
        self.api_key = os.getenv("SENTINEL_API_KEY")
        self.base_url = "https://services.sentinel-hub.com/api/v1/process"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        self.logger = logging.getLogger(__name__)

    async def fetch_ndvi_data(self, land_id: str, coordinates: Dict[str, float], start_date: str, end_date: str) -> List[Dict]:
        payload = {
            "input": {
                "bounds": {
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [[
                            [coordinates["longitude_min"], coordinates["latitude_min"]],
                            [coordinates["longitude_min"], coordinates["latitude_max"]],
                            [coordinates["longitude_max"], coordinates["latitude_max"]],
                            [coordinates["longitude_max"], coordinates["latitude_min"]],
                            [coordinates["longitude_min"], coordinates["latitude_min"]]
                        ]]
                    },
                    "properties": {
                        "crs": "EPSG:4326"
                    }
                },
                "data": [{
                    "type": "sentinel-2-l1c",
                    "dataFilter": {
                        "timeRange": {
                            "from": start_date,
                            "to": end_date
                        }
                    }
                }]
            },
            "output": {
                "width": 512,
                "height": 512,
                "responses": [{
                    "identifier": "default",
                    "format": {
                        "type": "image/tiff"
                    }
                }]
            }
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(self.base_url, json=payload, headers=self.headers)
                response.raise_for_status()
                ndvi_data = response.json()
                return ndvi_data.get("outputs", [])
        except httpx.HTTPStatusError as e:
            self.logger.error(f"HTTP error occurred: {e.response.status_code} - {e.response.text}")
            return []
        except Exception as e:
            self.logger.error(f"An error occurred: {str(e)}")
            return []
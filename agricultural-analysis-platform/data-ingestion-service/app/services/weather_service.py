from datetime import datetime, timedelta
from typing import Optional, List, Dict
import httpx
import logging
import os

class WeatherDataFetcher:
    def __init__(self, api_key: Optional[str] = None):
        # Open-Meteo doesn't require an API key!
        self.api_key = api_key  # Kept for compatibility but not used
        self.base_url = "https://archive-api.open-meteo.com/v1/archive"
        self.logger = logging.getLogger(__name__)

    async def fetch_weather_data(self, land_id: str, latitude: float, longitude: float, start_date: str, end_date: str) -> List[Dict]:
        """
        Fetch historical weather data from Open-Meteo API (FREE, no API key required!)
        Raises exceptions if API calls fail - NO FALLBACK to simulated data
        
        Open-Meteo provides:
        - Free unlimited API access
        - Historical weather data from 1940 onwards
        - High-quality data from national weather services
        - No authentication required
        """
        
        self.logger.info(f"Fetching weather data from Open-Meteo API (FREE service)")
        
        # Open-Meteo expects dates in YYYY-MM-DD format
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "start_date": start_date,
            "end_date": end_date,
            "daily": [
                "temperature_2m_mean",
                "temperature_2m_max", 
                "temperature_2m_min",
                "precipitation_sum",
                "rain_sum",
                "windspeed_10m_max",
                "relative_humidity_2m_mean"
            ],
            "timezone": "auto"
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                data = response.json()
                
                # Process the response
                weather_data = self._process_open_meteo_data(data, land_id)
                
                self.logger.info(f"Successfully fetched {len(weather_data)} daily weather records from Open-Meteo")
                return weather_data
                
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP {e.response.status_code}: {e.response.text}"
            self.logger.error(f"Open-Meteo API error: {error_msg}")
            
            if e.response.status_code == 400:
                raise ValueError(
                    f"Open-Meteo API bad request (400). "
                    f"Check your coordinates (lat: {latitude}, lon: {longitude}) and date range."
                )
            elif e.response.status_code == 429:
                raise ValueError("Open-Meteo API rate limit exceeded. Please try again later.")
            else:
                raise ValueError(f"Open-Meteo API error ({e.response.status_code}): {e.response.text}")
                
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            self.logger.error(f"Error fetching weather data: {error_msg}")
            raise ValueError(f"Failed to fetch weather data from Open-Meteo: {str(e)}")

    def _process_open_meteo_data(self, data: dict, land_id: str) -> List[Dict]:
        """
        Process Open-Meteo API response into our format
        """
        weather_records = []
        
        # Extract daily data
        daily = data.get("daily", {})
        dates = daily.get("time", [])
        temps_mean = daily.get("temperature_2m_mean", [])
        temps_max = daily.get("temperature_2m_max", [])
        temps_min = daily.get("temperature_2m_min", [])
        precipitation = daily.get("precipitation_sum", [])
        rain = daily.get("rain_sum", [])
        wind_speed = daily.get("windspeed_10m_max", [])
        humidity = daily.get("relative_humidity_2m_mean", [])
        
        # Combine all data points
        for i in range(len(dates)):
            weather_records.append({
                "land_id": land_id,
                "timestamp": dates[i],  # ISO format string: YYYY-MM-DD
                "temperature": temps_mean[i] if i < len(temps_mean) else None,
                "temperature_max": temps_max[i] if i < len(temps_max) else None,
                "temperature_min": temps_min[i] if i < len(temps_min) else None,
                "rainfall": rain[i] if i < len(rain) else 0,
                "precipitation": precipitation[i] if i < len(precipitation) else 0,
                "humidity": humidity[i] if i < len(humidity) else None,
                "wind_speed": wind_speed[i] if i < len(wind_speed) else None,
                "source": "Open-Meteo"
            })
        
        return weather_records
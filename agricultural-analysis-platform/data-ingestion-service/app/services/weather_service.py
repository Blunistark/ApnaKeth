from datetime import datetime, timedelta
import httpx
import logging
import os

class WeatherDataFetcher:
    def __init__(self):
        self.api_key = os.getenv("OPENWEATHER_API_KEY")
        self.base_url = "https://api.openweathermap.org/data/2.5/onecall/timemachine"
        self.logger = logging.getLogger(__name__)

    async def fetch_weather_data(self, land_id: str, latitude: float, longitude: float, start_date: str, end_date: str):
        start_timestamp = int(datetime.strptime(start_date, "%Y-%m-%d").timestamp())
        end_timestamp = int(datetime.strptime(end_date, "%Y-%m-%d").timestamp())
        weather_data = []

        for timestamp in range(start_timestamp, end_timestamp + 1, 86400):  # Daily data
            params = {
                "lat": latitude,
                "lon": longitude,
                "dt": timestamp,
                "appid": self.api_key,
                "units": "metric"
            }
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.get(self.base_url, params=params)
                    response.raise_for_status()
                    data = response.json()
                    weather_data.append(self._extract_weather_info(data, timestamp))
            except httpx.HTTPStatusError as e:
                self.logger.error(f"HTTP error occurred: {e.response.status_code} - {e.response.text}")
            except Exception as e:
                self.logger.error(f"An error occurred while fetching weather data: {str(e)}")

        return weather_data

    def _extract_weather_info(self, data, timestamp):
        return {
            "timestamp": datetime.fromtimestamp(timestamp).isoformat(),
            "temperature": data['current']['temp'],
            "rainfall": data.get('current', {}).get('rain', {}).get('1h', 0),
            "humidity": data['current']['humidity'],
            "wind_speed": data['current']['wind_speed'],
            "source": "OpenWeather"
        }
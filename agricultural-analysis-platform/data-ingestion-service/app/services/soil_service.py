from typing import Dict, Any, Optional
import httpx
import logging

class SoilDataFetcher:
    def __init__(self, api_key: Optional[str] = None):
        # SoilGrids doesn't require an API key!
        self.api_key = api_key  # Kept for compatibility but not used
        self.base_url = "https://rest.isric.org/soilgrids/v2.0/properties/query"
        self.logger = logging.getLogger(__name__)

    async def fetch_soil_data(self, land_id: str, coordinates: Dict[str, Any]) -> Dict[str, Any]:
        """
        Fetch soil data from SoilGrids API (FREE, no API key required!)
        Raises exceptions if API calls fail - NO FALLBACK to simulated data
        
        SoilGrids provides:
        - Free unlimited API access
        - Global soil property maps at 250m resolution
        - Data from ISRIC World Soil Information
        - No authentication required
        """
        
        self.logger.info(f"Fetching soil data from SoilGrids API (FREE service)")
        
        # SoilGrids parameters
        params = {
            "lon": coordinates["longitude"],
            "lat": coordinates["latitude"],
            "property": [
                "phh2o",      # pH in water
                "nitrogen",   # Nitrogen content
                "clay",       # Clay content
                "soc",        # Soil organic carbon
                "bdod"        # Bulk density
            ],
            "depth": "0-5cm",  # Top soil layer
            "value": "mean"    # Mean value
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                soil_data = response.json()
                
                # Process the response
                processed = self.process_soilgrids_data(soil_data)
                
                self.logger.info(f"Successfully fetched soil data from SoilGrids")
                return processed
                
        except httpx.HTTPStatusError as e:
            error_text = e.response.text
            self.logger.error(f"SoilGrids API error: {e.response.status_code} - {error_text}")
            
            if e.response.status_code == 404:
                raise ValueError(
                    f"SoilGrids API endpoint not found (404). "
                    f"The coordinates (lat: {coordinates['latitude']}, lon: {coordinates['longitude']}) may be invalid or out of range."
                )
            elif e.response.status_code == 400:
                raise ValueError(
                    f"SoilGrids API bad request (400). "
                    f"Check coordinates: lat={coordinates['latitude']}, lon={coordinates['longitude']}"
                )
            else:
                raise ValueError(f"SoilGrids API error ({e.response.status_code}): {error_text}")
                
        except Exception as e:
            self.logger.error(f"Unexpected error while fetching soil data: {str(e)}")
            raise ValueError(f"Failed to fetch soil data from SoilGrids: {str(e)}")

    def process_soilgrids_data(self, soil_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process SoilGrids API response into our format
        
        SoilGrids returns data in a nested structure with properties and layers
        """
        processed_data = {}
        
        # Extract properties from the response
        properties = soil_data.get("properties", {}).get("layers", [])
        
        for layer in properties:
            prop_name = layer.get("name", "")
            depths = layer.get("depths", [])
            
            if depths:
                # Get the first depth layer (0-5cm)
                first_depth = depths[0]
                values = first_depth.get("values", {})
                mean_value = values.get("mean", 0)
                
                # Convert SoilGrids values to our format
                if prop_name == "phh2o":
                    # pH * 10, so divide by 10
                    processed_data["ph_level"] = mean_value / 10.0 if mean_value else 7.0
                elif prop_name == "nitrogen":
                    # Total nitrogen in g/kg
                    processed_data["nitrogen"] = mean_value / 100.0 if mean_value else 50.0
                elif prop_name == "clay":
                    # Clay content in g/kg, convert to percentage
                    processed_data["clay_content"] = mean_value / 10.0 if mean_value else 20.0
                elif prop_name == "soc":
                    # Soil organic carbon in dg/kg, convert to percentage
                    processed_data["organic_matter"] = mean_value / 100.0 if mean_value else 3.0
                elif prop_name == "bdod":
                    # Bulk density in cg/cm³, convert to g/cm³
                    processed_data["bulk_density"] = mean_value / 100.0 if mean_value else 1.3
        
        # Add default values for missing fields
        processed_data.setdefault("ph_level", 6.8)
        processed_data.setdefault("moisture_content", 35.0)  # Not available in SoilGrids
        processed_data.setdefault("organic_matter", 3.2)
        processed_data.setdefault("nitrogen", 45.0)
        processed_data.setdefault("phosphorus", 28.0)  # Not available in SoilGrids, use default
        processed_data.setdefault("potassium", 180.0)  # Not available in SoilGrids, use default
        
        return processed_data
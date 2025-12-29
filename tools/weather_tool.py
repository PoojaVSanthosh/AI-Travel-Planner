from typing import Dict, Any, Optional
from langchain_core.tools import tool

from utils.weather_api import fetch_weather


@tool("lookup_weather")
def lookup_weather(
    start_date: str,
    end_date: str,
    city: Optional[str] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Lookup weather using latitude & longitude.
    City is optional and kept for schema compatibility.
    """

    if latitude is None or longitude is None:
        return {
            "error": "Latitude and longitude are required for weather lookup."
        }

    return fetch_weather(
        latitude=latitude,
        longitude=longitude,
        start_date=start_date,
        end_date=end_date,
    )

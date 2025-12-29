from typing import Dict, Any
from datetime import date, timedelta
import requests

from config.settings import (
    OPEN_METEO_BASE_URL,
    WEATHER_DAILY_PARAMS,
    WEATHER_TIMEZONE,
)

# Open-Meteo forecast limit (safe bound)
MAX_FORECAST_DAYS = 14


def _validate_and_clamp_dates(start_date: str, end_date: str) -> tuple[str, str]:
    """
    Ensure dates are valid and within Open-Meteo forecast limits.
    """
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    today = date.today()
    max_allowed = today + timedelta(days=MAX_FORECAST_DAYS)

    # No past dates
    if start < today:
        start = today

    # Clamp future range
    if end > max_allowed:
        end = max_allowed

    # Ensure ordering
    if start > end:
        start = end

    return start.isoformat(), end.isoformat()


def fetch_weather(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str,
) -> Dict[str, Any]:
    """
    Fetch daily weather data from Open-Meteo.
    Safe for Streamlit and LangChain tools.
    """

    try:
        start_date, end_date = _validate_and_clamp_dates(
            start_date, end_date
        )

        params = {
            "latitude": latitude,
            "longitude": longitude,
            "daily": WEATHER_DAILY_PARAMS,
            "start_date": start_date,
            "end_date": end_date,
            "timezone": WEATHER_TIMEZONE,
        }

        response = requests.get(
            OPEN_METEO_BASE_URL,
            params=params,
            timeout=10,
        )

        # Graceful failure instead of crash
        if response.status_code != 200:
            return {
                "error": "Weather data unavailable for selected dates",
                "status_code": response.status_code,
                "details": response.text,
            }

        return response.json()

    except ValueError as ve:
        return {
            "error": "Invalid date format. Expected YYYY-MM-DD.",
            "details": str(ve),
        }

    except requests.RequestException as re:
        return {
            "error": "Weather service request failed",
            "details": str(re),
        }

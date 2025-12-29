import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

OPEN_METEO_BASE_URL = "https://api.open-meteo.com/v1/forecast"
WEATHER_DAILY_PARAMS = "temperature_2m_max"
WEATHER_TIMEZONE = "auto"

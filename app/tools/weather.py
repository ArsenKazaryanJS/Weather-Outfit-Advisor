# LangChain-инструмент для получения погоды (сейчас не используется напрямую,
# но оставлен на случай, если понадобится агент с tools).

from langchain_core.tools import tool
from app.services.weather_api import fetch_weather, format_weather, WeatherAPIError


@tool
def get_weather(city: str) -> str:
    """Get current weather for the specified city."""
    try:
        weather = fetch_weather(city)
        return format_weather(weather)
    except WeatherAPIError as e:
        return f"Error: {e}"

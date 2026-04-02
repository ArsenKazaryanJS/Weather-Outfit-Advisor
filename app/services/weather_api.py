# Модуль для работы с API OpenWeatherMap.
# Отправляет HTTP-запрос, получает данные о погоде, форматирует их в текст.

import requests
from app.config import WEATHER_API_KEY, UNITS


# Своё исключение для ошибок погоды — чтобы отличать от других ошибок
class WeatherAPIError(Exception):
    pass


def fetch_weather(city: str) -> dict:
    """Получить данные о погоде для города. Возвращает словарь с нужными полями."""

    # Проверяем, что API-ключ задан
    if not WEATHER_API_KEY:
        raise WeatherAPIError(
            "OpenWeatherMap API key is not set. "
            "Please set WEATHER_API_KEY in the .env file."
        )

    # Параметры запроса к API
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,                  # название города
        "appid": "5c2da55d6ffcc0336e5678e8aa633f5a",   # ключ API
        "units": UNITS,             # единицы (metric = °C, м/с)
        "lang": "en",               # язык описания погоды
    }

    # Отправляем запрос (макс. 10 сек ожидания)
    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.ConnectionError:
        raise WeatherAPIError("No internet connection. Please check your network.")
    except requests.Timeout:
        raise WeatherAPIError("Weather server request timed out.")

    # Проверяем код ответа
    if response.status_code == 401:
        raise WeatherAPIError("Invalid OpenWeatherMap API key. Check WEATHER_API_KEY in .env.")
    if response.status_code == 404:
        raise WeatherAPIError(f"City '{city}' not found. Please check the spelling.")
    if response.status_code != 200:
        raise WeatherAPIError(f"Weather API error (code {response.status_code}). Try again later.")

    # Разбираем JSON-ответ и достаём нужные поля
    data = response.json()

    weather_info = {
        "city": data.get("name", city),              # название города
        "temp": data["main"]["temp"],                 # температура
        "feels_like": data["main"]["feels_like"],     # ощущается как
        "humidity": data["main"]["humidity"],          # влажность %
        "description": data["weather"][0]["description"],  # описание (облачно, ясно...)
        "wind_speed": data["wind"]["speed"],           # скорость ветра
        "wind_gust": data["wind"].get("gust", 0),     # порывы ветра (может не быть)
        "rain_1h": data.get("rain", {}).get("1h", 0), # дождь за час (может не быть)
        "snow_1h": data.get("snow", {}).get("1h", 0), # снег за час (может не быть)
    }

    return weather_info


def format_weather(weather: dict) -> str:
    """Превратить словарь с погодой в читаемый текст."""

    lines = [
        f"City: {weather['city']}",
        f"Temperature: {weather['temp']}°C",
        f"Feels like: {weather['feels_like']}°C",
        f"Humidity: {weather['humidity']}%",
        f"Description: {weather['description']}",
        f"Wind: {weather['wind_speed']} m/s",
    ]

    # Добавляем необязательные поля, только если они не нулевые
    if weather["wind_gust"]:
        lines.append(f"Wind gusts: {weather['wind_gust']} m/s")
    if weather["rain_1h"]:
        lines.append(f"Rain (1h): {weather['rain_1h']} mm")
    if weather["snow_1h"]:
        lines.append(f"Snow (1h): {weather['snow_1h']} mm")

    return "\n".join(lines)

# Загрузка настроек из файла .env

import os
from dotenv import load_dotenv

load_dotenv()  # читаем .env файл

WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "")            # ключ API погоды
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")       # модель Ollama
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")  # адрес Ollama
DEFAULT_CITY = os.getenv("DEFAULT_CITY", "Yerevan")           # город по умолчанию
UNITS = os.getenv("UNITS", "metric")                          # единицы (metric = °C)

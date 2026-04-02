# Модуль для генерации совета по одежде на основе погоды.
# Сначала получаем погоду (обычный HTTP-запрос), потом один раз спрашиваем модель.

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from app.config import OLLAMA_MODEL, OLLAMA_BASE_URL
from app.services.weather_api import WeatherAPIError, fetch_weather, format_weather

# Системный промпт — инструкция для модели, как отвечать
SYSTEM_PROMPT = (
    "You are a creative clothing advisor. Based on weather data, give short and useful outfit advice.\n\n"
    "Rules:\n"
    "- One sentence per item, be specific (name exact clothing items, or styles).\n"
    "- Consider temperature, wind, humidity and precipitation together.\n"
    "- If rain or snow: always recommend waterproof options.\n"
    "- If wind > 5 m/s: recommend wind-resistant layers.\n"
    "- IMPORTANT: Every response must be unique — vary clothing items, colors, "
    "materials, and styles each time. Never repeat the same combination twice.\n\n"
    "Format (follow exactly):\n"
    "🌤 Weather: [city, temp, feels like, wind, conditions — one line].\n"
    "🧥 Outer: [specific jacket/coat or 'Not needed' if warm].\n"
    "👕 Top: [specific shirt/sweater].\n"
    "👖 Bottom: [specific pants/shorts].\n"
    "👟 Shoes: [specific footwear].\n"
    "🎒 Extras: [umbrella/hat/sunglasses/gloves if needed, otherwise 'None'].\n\n"
    "No greetings, no explanations. Exactly 6 lines. English only."
)


def run_agent(city: str) -> str:
    # Шаг 1: получаем погоду. Если ошибка — возвращаем сразу, без вызова модели.
    try:
        weather = fetch_weather(city)
        weather_text = format_weather(weather)
    except WeatherAPIError as e:
        return f"⚠️ {e}"

    # Шаг 2: создаём модель
    llm = ChatOllama(
        model=OLLAMA_MODEL,            # какая модель (из .env)
        base_url=OLLAMA_BASE_URL,      # адрес Ollama (из .env)
        temperature=0.9,               # высокое значение — больше разнообразия
        num_predict=400,               # максимум токенов в ответе
    )

    # Шаг 3: собираем промпт из системной инструкции + данных пользователя
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human",
         "City: {city}\n\n"
         "Weather data:\n{weather}\n\n"
         "Give advice in the specified format."),
    ])

    # Шаг 4: отправляем один запрос к модели и возвращаем текст ответа
    chain = prompt | llm
    message = chain.invoke({"city": city, "weather": weather_text})
    return message.content

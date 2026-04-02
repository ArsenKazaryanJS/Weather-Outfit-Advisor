# Weather & Outfit Advisor — Local AI Agent

A Python desktop application: the user enters a city name, the app fetches weather data via the OpenWeatherMap API, and a local language model (Ollama, `qwen3:4b`) generates clothing advice.

## Stack

- **Python 3.11+**
- **LangChain** + **langchain-classic** — agent orchestration with tools
- **langchain-ollama** — Ollama integration (ChatOllama)
- **Ollama** — local LLM runner (`qwen3:4b`)
- **OpenWeatherMap API** — real-time weather data
- **customtkinter** — GUI


## Installation & Setup

### 1. Install Ollama

Download and install Ollama: [https://ollama.com/download](https://ollama.com/download)

### 2. Download the model

```bash
ollama pull qwen3:4b
```

Verify:

```bash
ollama run qwen3:4b "Hello"
```

### 3. Configure environment

```bash
cp example.env .env
```

The API key is already included in `example.env`. No registration needed.

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Start Ollama (if not already running)

```bash
ollama serve
```

### 6. Run the application

```bash
python main.py
```

## Docker

### 1. Configure environment

```bash
cp example.env .env
```

### 2. Start everything

```bash
docker compose up --build
```

This starts two containers:
- **ollama** — local LLM server
- **app** — the advisor app in CLI mode

### 3. Pull the model (first time only)

In a separate terminal:

```bash
docker exec -it ollama ollama pull llama3.2:1b
```

### 4. Run with a specific city

```bash
docker compose run --rm app --city "London"
```

### 5. Stop

```bash
docker compose down
```

---

## How to change the model

Change `OLLAMA_MODEL` in the `.env` file:

```
OLLAMA_MODEL=qwen3:4b
```

Download the model first: `ollama pull qwen3:4b`

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `Connection refused` on request | Make sure Ollama is running: `ollama serve` |
| Model not found | Run `ollama pull llama3.2:1b` |
| 401 from OpenWeatherMap | Make sure `.env` exists: `cp example.env .env` |
| City not found | Check the spelling of the city name |

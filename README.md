# Telegram Bot with LLM Integration

A two-microservice Python system: a **Telegram Bot client service** and an **LLM Agent service** that communicates with a local LLM (Lemonade/OpenAI-compatible), connected via REST API.

## Architecture

```
Telegram User  <-->  telegram-bot-service (aiogram)  <-->  llm-agent-service (FastAPI)  <-->  Local LLM (Lemonade)
```

- **telegram-bot-service** -- Handles Telegram interactions via aiogram v3, forwards user messages to the LLM Agent Service over HTTP.
- **llm-agent-service** -- FastAPI REST service that manages conversation history and communicates with the local LLM using the OpenAI-compatible API.

## Quick Start

### 1. Configure environment variables

```bash
cp telegram-bot-service/.env.example telegram-bot-service/.env
cp llm-agent-service/.env.example llm-agent-service/.env
```

Edit each `.env` file with your actual values (Telegram token, LLM address, etc.).

### 2. Run with Docker Compose

```bash
docker compose up --build
```

### 3. Run locally (without Docker)

**LLM Agent Service:**

```bash
cd llm-agent-service
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8001
```

**Telegram Bot Service** (in a separate terminal):

```bash
cd telegram-bot-service
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m app.main
```

## API Endpoints (LLM Agent Service)

| Method | Endpoint           | Description                          |
|--------|--------------------|--------------------------------------|
| POST   | `/api/v1/chat`     | Send a message and get LLM response  |
| POST   | `/api/v1/clear`    | Clear conversation history           |
| GET    | `/api/v1/health`   | Health check                         |
| GET    | `/api/v1/models`   | List available models                |

## Bot Commands

| Command   | Description                        |
|-----------|------------------------------------|
| `/start`  | Welcome message                    |
| `/help`   | List available commands            |
| `/model`  | Show current model info            |
| `/clear`  | Clear conversation context         |

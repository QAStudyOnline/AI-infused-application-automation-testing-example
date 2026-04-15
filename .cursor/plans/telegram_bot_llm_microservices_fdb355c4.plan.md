---
name: Telegram Bot LLM Microservices
overview: "Design and implement a two-microservice Python system: a Telegram Bot client service and an LLM-agent service that communicates with a local LLM (Lemonade/OpenAI-compatible at 192.168.0.215:8000), connected via REST API."
todos:
  - id: project-scaffold
    content: "Create project structure: directories, .gitignore, README.md, .env.example files, requirements.txt for both services"
    status: completed
  - id: llm-agent-config
    content: Implement llm-agent-service config (pydantic-settings) and Pydantic schemas (request/response models)
    status: completed
  - id: llm-agent-provider
    content: Implement BaseLLMProvider (abstract) and OpenAIProvider (concrete) with OpenAI SDK pointing at Lemonade
    status: completed
  - id: llm-agent-service
    content: Implement LLMService (conversation history management) and FastAPI routes (/chat, /clear, /health, /models)
    status: completed
  - id: llm-agent-main
    content: Implement llm-agent-service main.py entry point with FastAPI app and Dockerfile
    status: completed
  - id: tg-bot-config
    content: Implement telegram-bot-service config and LLMClient (httpx async client to agent service)
    status: completed
  - id: tg-bot-handlers
    content: Implement BaseHandler (abstract), CommandHandler (/start, /help, /model, /clear), MessageHandler (forwards to LLM)
    status: completed
  - id: tg-bot-main
    content: Implement telegram-bot-service main.py (aiogram bot startup, router registration) and Dockerfile
    status: completed
  - id: docker-compose
    content: Create docker-compose.yml wiring both services together with health checks and networking
    status: completed
isProject: false
---

# Telegram Bot with LLM Integration -- Microservice Architecture

## Architecture Overview

Two independent Python microservices communicating over REST:

```mermaid
flowchart LR
  subgraph userSide [User]
    TelegramUser["Telegram User"]
  end

  subgraph botService [Telegram Bot Service]
    TGBot["telegram-bot-service\n(FastAPI + aiogram)"]
  end

  subgraph agentService [LLM Agent Service]
    LLMAgent["llm-agent-service\n(FastAPI + OpenAI SDK)"]
  end

  subgraph llmBackend [Local LLM]
    Lemonade["Lemonade Server\n192.168.0.215:8000"]
  end

  TelegramUser -->|"Telegram API"| TGBot
  TGBot -->|"POST /api/v1/chat"| LLMAgent
  LLMAgent -->|"OpenAI-compat API"| Lemonade
```

## Project Structure

```
Demo_16_04_2026_AI_Conf/
├── telegram-bot-service/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # Entry point, bot startup
│   │   ├── config.py            # Settings (TELEGRAM_TOKEN, agent URL)
│   │   ├── handlers/
│   │   │   ├── __init__.py
│   │   │   ├── base_handler.py  # Abstract base handler
│   │   │   ├── message_handler.py
│   │   │   └── command_handler.py
│   │   └── services/
│   │       ├── __init__.py
│   │       └── llm_client.py    # HTTP client to LLM Agent Service
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── llm-agent-service/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app entry
│   │   ├── config.py            # Settings (LLM URL, model name)
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py        # REST endpoints
│   │   │   └── schemas.py       # Pydantic request/response models
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── base_llm_provider.py  # Abstract LLM provider
│   │       ├── openai_provider.py    # OpenAI-compatible provider
│   │       └── llm_service.py        # Orchestrator / facade
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── docker-compose.yml
├── .gitignore
└── README.md
```

## Service 1: Telegram Bot Service

**Stack**: `aiogram` (async Telegram framework) + `httpx` (async HTTP client) + `pydantic-settings`

### Key design decisions
- **aiogram v3** -- modern async Telegram bot framework with middleware, routers, and handler dispatch
- **httpx** -- async HTTP client for calling the LLM Agent Service REST API
- Follows OOP principles: abstract `BaseHandler` with concrete `MessageHandler` and `CommandHandler`

### Config (`telegram-bot-service/app/config.py`)
- `TELEGRAM_TOKEN` -- from env / `.env` file
- `LLM_AGENT_URL` -- default `http://llm-agent-service:8001` (Docker network name)
- `REQUEST_TIMEOUT` -- timeout for LLM agent calls (default 120s for local LLM)

### Flow
1. User sends a message in Telegram
2. `MessageHandler` receives it, calls `LLMClient.get_response(user_message, chat_id)`
3. `LLMClient` sends `POST {LLM_AGENT_URL}/api/v1/chat` with JSON body
4. Bot sends the LLM response back to the user

### Commands
- `/start` -- welcome message
- `/help` -- list commands
- `/model` -- show current model info
- `/clear` -- clear conversation context for this chat

## Service 2: LLM Agent Service

**Stack**: `FastAPI` + `openai` Python SDK + `pydantic` + `pydantic-settings`

### Key design decisions
- Uses the **OpenAI Python SDK** pointed at the local Lemonade server (`base_url="http://192.168.0.215:8000/v1"`) -- Lemonade exposes an OpenAI-compatible API
- **Strategy pattern** for LLM providers: abstract `BaseLLMProvider` with `OpenAIProvider` implementation -- easy to swap or add providers
- **In-memory conversation history** per `chat_id` (dict of lists), with configurable max context length

### REST API Endpoints

**`POST /api/v1/chat`**
```python
# Request
{
  "chat_id": "12345",
  "message": "What is the capital of France?",
  "system_prompt": "You are a helpful assistant."  # optional
}

# Response
{
  "chat_id": "12345",
  "response": "The capital of France is Paris.",
  "model": "Gemma-4-E2B-it-GGUF",
  "usage": {"prompt_tokens": 25, "completion_tokens": 12}
}
```

**`POST /api/v1/clear`** -- clear conversation history for a `chat_id`

**`GET /api/v1/health`** -- health check (also pings LLM backend)

**`GET /api/v1/models`** -- list available models from Lemonade

### Config (`llm-agent-service/app/config.py`)
- `LLM_BASE_URL` -- default `http://192.168.0.215:8000/v1`
- `LLM_API_KEY` -- default `"lemonade"` (required by SDK but unused by Lemonade)
- `LLM_MODEL` -- default model name (e.g. `"Gemma-4-E2B-it-GGUF"`)
- `MAX_CONTEXT_MESSAGES` -- max conversation history length (default 20)
- `DEFAULT_SYSTEM_PROMPT` -- default system prompt

### LLM Provider (Strategy Pattern)

```python
# Abstract base
class BaseLLMProvider(ABC):
    @abstractmethod
    async def chat_completion(self, messages: list[dict], model: str) -> ChatResponse: ...
    @abstractmethod
    async def list_models(self) -> list[str]: ...

# Concrete implementation
class OpenAIProvider(BaseLLMProvider):
    def __init__(self, base_url: str, api_key: str):
        self._client = AsyncOpenAI(base_url=base_url, api_key=api_key)
    
    async def chat_completion(self, messages, model) -> ChatResponse:
        response = await self._client.chat.completions.create(
            model=model, messages=messages
        )
        return ChatResponse(...)
```

## Docker Compose Setup

```yaml
services:
  telegram-bot-service:
    build: ./telegram-bot-service
    env_file: ./telegram-bot-service/.env
    depends_on:
      llm-agent-service:
        condition: service_healthy
    restart: unless-stopped

  llm-agent-service:
    build: ./llm-agent-service
    ports:
      - "8001:8001"
    env_file: ./llm-agent-service/.env
    extra_hosts:
      - "host.docker.internal:host-gateway"
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8001/api/v1/health"]
      interval: 10s
      retries: 3
    restart: unless-stopped
```

- The LLM at `192.168.0.215:8000` is accessed directly (LAN address reachable from Docker)
- Services communicate over Docker internal network (`llm-agent-service:8001`)

## OOP Design Principles Applied

- **Abstraction & Inheritance**: `BaseHandler` for Telegram handlers, `BaseLLMProvider` for LLM backends
- **Encapsulation**: private `_client`, `_history` fields; public interfaces via methods
- **Polymorphism**: swap `OpenAIProvider` for a future `OllamaProvider` without changing `LLMService`
- **Composition over Inheritance**: `LLMService` composes a `BaseLLMProvider` instance; `MessageHandler` composes an `LLMClient`
- **Dependency Injection**: providers and clients injected via constructors

## Dependencies

### telegram-bot-service/requirements.txt
- `aiogram>=3.15`
- `httpx>=0.28`
- `pydantic-settings>=2.7`
- `python-dotenv>=1.0`

### llm-agent-service/requirements.txt
- `fastapi>=0.115`
- `uvicorn[standard]>=0.34`
- `openai>=1.60`
- `pydantic>=2.10`
- `pydantic-settings>=2.7`
- `python-dotenv>=1.0`

## Implementation Order

Build bottom-up: LLM Agent Service first (testable independently via curl/Postman), then Telegram Bot Service on top.

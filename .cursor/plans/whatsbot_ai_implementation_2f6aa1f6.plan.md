---
name: WhatsBot AI Implementation
overview: Build a Python WhatsApp bot using PyWa (WhatsApp Cloud API) + FastAPI that routes user messages to either OpenAI or a local LLM via Lemonade Server (OpenAI-compatible API at http://192.168.0.215:8000), with conversation history, provider switching, and clean OOP architecture.
todos:
  - id: project-setup
    content: Create project structure, requirements.txt, .env.example, and README.md
    status: pending
  - id: config
    content: Implement config.py with Pydantic settings for all env vars
    status: pending
  - id: llm-services
    content: Build BaseLLMService, OpenAIService, LemonadeService, and LLMServiceFactory
    status: pending
  - id: conversation
    content: Implement ConversationManager with per-user history tracking
    status: pending
  - id: message-handler
    content: Create WhatsApp message handler with commands (/reset, /provider, /model, /help)
    status: pending
  - id: main-app
    content: Wire up FastAPI + PyWa + services in main.py entry point
    status: pending
  - id: test-local
    content: Test end-to-end with ngrok + Lemonade server at 192.168.0.215:8000
    status: pending
isProject: false
---

# WhatsBot with AI Integration - Implementation Plan

## Architecture Overview

```mermaid
flowchart LR
    User["WhatsApp User"] -->|message| Meta["Meta Cloud API"]
    Meta -->|webhook POST| Ngrok["ngrok tunnel"]
    Ngrok -->|forward| FastAPI["FastAPI Server\n(PyWa)"]
    FastAPI -->|route| LLMRouter["LLM Router"]
    LLMRouter -->|if local| Lemonade["Lemonade Server\n192.168.0.215:8000"]
    LLMRouter -->|if openai| OpenAI["OpenAI API"]
    Lemonade -->|response| LLMRouter
    OpenAI -->|response| LLMRouter
    LLMRouter -->|reply| FastAPI
    FastAPI -->|send message| Meta
    Meta -->|deliver| User
```

## Tech Stack

- **Python 3.12+**
- **PyWa 3.9+** -- WhatsApp Cloud API framework
- **FastAPI** -- web server for webhook handling
- **OpenAI Python SDK** -- unified client for both OpenAI and Lemonade (both are OpenAI-compatible)
- **Pydantic** -- settings and validation
- **python-dotenv** -- environment variable management

## Project Structure

```
whatsbot/
  app/
    __init__.py
    main.py              # FastAPI app entry point
    config.py            # Pydantic settings (env vars)
    handlers/
      __init__.py
      message_handler.py # WhatsApp message handler
    services/
      __init__.py
      llm_service.py     # Abstract LLM service + factory
      openai_service.py  # OpenAI implementation
      lemonade_service.py# Lemonade (local LLM) implementation
    models/
      __init__.py
      conversation.py    # Conversation history model
    utils/
      __init__.py
      logger.py          # Logging configuration
  .env.example           # Template for env vars
  requirements.txt       # Dependencies
  README.md              # Setup instructions
```

## Key Design Decisions

### 1. Unified LLM Interface via OpenAI SDK

Both OpenAI and Lemonade Server expose OpenAI-compatible `/chat/completions` endpoints. We use the **OpenAI Python SDK** for both, changing only `base_url` and `api_key`:

- **OpenAI**: `base_url="https://api.openai.com/v1"`, `api_key=OPENAI_API_KEY`
- **Lemonade**: `base_url="http://192.168.0.215:8000/api/v1"`, `api_key="lemonade"` (dummy key)

### 2. Strategy Pattern for LLM Providers

Abstract base class `BaseLLMService` with concrete implementations. A factory selects the provider based on configuration or per-user command.

### 3. In-Memory Conversation History

Simple dict-based conversation store keyed by WhatsApp user phone number. Keeps the last N messages per user for context.

## Configuration (`.env`)

```
# WhatsApp Cloud API
WHATSAPP_PHONE_ID=your_phone_id
WHATSAPP_TOKEN=your_access_token
WHATSAPP_APP_ID=your_app_id
WHATSAPP_APP_SECRET=your_app_secret
WHATSAPP_VERIFY_TOKEN=your_random_verify_token
WHATSAPP_CALLBACK_URL=https://your-subdomain.ngrok.io

# LLM Provider: "openai" or "lemonade"
LLM_PROVIDER=lemonade

# OpenAI
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini

# Lemonade (Local LLM)
LEMONADE_BASE_URL=http://192.168.0.215:8000/api/v1
LEMONADE_MODEL=auto

# Bot behavior
SYSTEM_PROMPT=You are a helpful assistant.
MAX_HISTORY_MESSAGES=20
```

## Core Components

### 1. `config.py` -- Pydantic Settings

Load all env vars via `pydantic-settings` with validation and defaults. Single source of truth for configuration.

### 2. `llm_service.py` -- Abstract LLM Service

```python
from abc import ABC, abstractmethod

class BaseLLMService(ABC):
    @abstractmethod
    async def get_completion(self, messages: list[dict]) -> str:
        ...

class LLMServiceFactory:
    @staticmethod
    def create(provider: str) -> BaseLLMService:
        if provider == "openai":
            return OpenAIService()
        elif provider == "lemonade":
            return LemonadeService()
```

### 3. `openai_service.py` and `lemonade_service.py`

Both use `openai.AsyncOpenAI` client, differing only in `base_url` and `api_key`. Streaming support optional.

### 4. `conversation.py` -- History Manager

In-memory dict (`phone_number -> list[messages]`) with a max length. Each message is `{"role": "user"|"assistant", "content": "..."}`.

### 5. `message_handler.py` -- WhatsApp Handler

Registers PyWa handlers for incoming text messages:
- Prepend system prompt + conversation history
- Call LLM service
- Send reply back via PyWa
- Store the exchange in history

Supports special commands:
- `/reset` -- clear conversation history
- `/provider openai|lemonade` -- switch LLM provider
- `/model <name>` -- change the model
- `/help` -- list commands

### 6. `main.py` -- App Entry Point

Create FastAPI app, initialize PyWa client, wire up handlers and services.

## WhatsApp Cloud API Setup (Prerequisites)

Before running the bot, the following manual steps are needed:

1. **Meta Developer Account** -- create at [developers.facebook.com](https://developers.facebook.com)
2. **Create App** -- add WhatsApp product to the app
3. **Get credentials** -- Phone Number ID, Token, App ID, App Secret
4. **ngrok** -- install and run `ngrok http 8000` to get a public HTTPS URL
5. **Webhook** -- PyWa auto-registers the webhook, or configure manually in Meta dashboard

## Bot Interaction Flow

```mermaid
sequenceDiagram
    participant U as WhatsApp User
    participant W as WhatsApp Cloud API
    participant B as WhatsBot (FastAPI + PyWa)
    participant L as LLM (OpenAI / Lemonade)

    U->>W: Send message
    W->>B: Webhook POST (message event)
    B->>B: Load conversation history
    B->>B: Build messages array (system + history + new msg)
    B->>L: POST /chat/completions
    L-->>B: AI response
    B->>B: Store exchange in history
    B->>W: Send reply via API
    W-->>U: Deliver reply
```

## Dependencies (`requirements.txt`)

- `pywa[fastapi]` -- WhatsApp Cloud API + FastAPI integration
- `openai` -- unified client for OpenAI and Lemonade
- `pydantic-settings` -- typed configuration
- `python-dotenv` -- env file loading
- `uvicorn` -- ASGI server

## Running the Bot

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Copy and fill env vars
cp .env.example .env

# 3. Start ngrok (separate terminal)
ngrok http 8000

# 4. Update WHATSAPP_CALLBACK_URL in .env with ngrok URL

# 5. Run the bot
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

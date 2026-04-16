# AI Agent Demo -- EPAM AI Conference 2026

Telegram Bot + LLM Agent microservice system with weather-based clothing recommendations, built entirely with AI-assisted coding in Cursor IDE.

## Architecture

```mermaid
flowchart LR
    User["Telegram User"] -->|message| Bot["telegram-bot-service\n(aiogram)"]
    Bot -->|"POST /api/v1/chat"| Agent["llm-agent-service\n(FastAPI + LangChain)"]
    Agent -->|"OpenAI API"| LLM["OpenAI"]
    Agent -->|"HTTP"| Weather["Open-Meteo API"]
```

**Services:**

| Service | Stack | Port |
|---------|-------|------|
| `llm-agent-service` | Python, FastAPI, LangChain, OpenAI SDK | 8001 |
| `telegram-bot-service` | Python, aiogram, httpx | -- |
| `e2e-tests` | Java 21, Spring AI 1.0, Cucumber 7, Allure 2.24 | -- |

## Tech Stack

**Backend:** Python 3.12, FastAPI, LangChain, OpenAI SDK, aiogram 3, httpx, Pydantic

**Testing (Python):** pytest, pytest-cov, DeepEval (LLM-as-judge)

**Testing (Java):** Spring Boot 3.4, Spring AI 1.0 (evaluators), Cucumber 7, Allure 2.24, JUnit 5

**LLM Provider:** OpenAI API (production). [Lemonade Server](https://lemonade-server.ai/) -- an open-source local AI server with OpenAI-compatible API -- is configured as an experimental alternative but has not been fully tested with the agent's tool-calling flow.

**Infrastructure:** Docker, Docker Compose

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.12+ (for local development)
- Java 21 + Maven (for E2E tests)
- A Telegram Bot token (from [@BotFather](https://t.me/BotFather))
- An OpenAI API key

### Setup

1. Configure environment files:

```bash
cp llm-agent-service/.env.example llm-agent-service/.env
cp telegram-bot-service/.env.example telegram-bot-service/.env
```

2. Edit `.env` files with your credentials (Telegram token, LLM URL, API key).

3. Start services:

```bash
make up
```

4. Talk to your bot on Telegram. Try: *"What should I wear in Kyiv today?"*

## Services

### llm-agent-service

FastAPI application with LangChain tool-calling agent.

**Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/chat` | Send a message, get AI response (with tool-calling) |
| POST | `/api/v1/clear` | Clear conversation history for a chat |
| GET | `/api/v1/health` | Health check + LLM reachability |
| GET | `/api/v1/models` | List available models |

**Key features:**
- Strategy pattern: `BaseLLMProvider` abstract class with `OpenAIProvider` implementation
- LangChain `@tool` for weather lookups via Open-Meteo (geocoding + forecast)
- In-memory conversation history per `chat_id`
- Configurable system prompt, max context length, agent retry logic

### telegram-bot-service

aiogram 3 Telegram bot that forwards user messages to the LLM agent.

**Commands:** `/start`, `/help`, `/model`, `/clear`

### e2e-tests

Java/Maven Cucumber BDD acceptance test framework with Spring AI evaluators.

**Feature files:** `health.feature`, `chat.feature`, `chat_weather.feature`, `llm_quality.feature`

**Spring profiles:**
- `openai` -- uses OpenAI API for evaluations
- `local-llm` -- uses [Lemonade Server](https://lemonade-server.ai/) (experimental, not fully tested)

## API Reference

- **Swagger UI:** `http://localhost:8001/docs` (run `make docs` to open)
- **ReDoc:** `http://localhost:8001/redoc`
- **Static spec:** [`llm-agent-service/openapi.json`](llm-agent-service/openapi.json)

Export the latest spec:

```bash
make openapi
```

## Testing

### Python Tests (llm-agent-service)

```bash
make test-deps               # install test dependencies
make test-unit               # unit + integration tests with coverage
make test-llm                # DeepEval LLM-as-judge (requires OPENAI_API_KEY)
make test                    # run all tests
```

Coverage report is generated at `llm-agent-service/reports/coverage_html/`.

### Java E2E Tests (e2e-tests)

```bash
make test-e2e-openai         # run with OpenAI evaluator
make test-e2e-smoke          # run @smoke scenarios only
make allure-report           # generate and open Allure HTML report
```

> **Note:** The `local-llm` profile targeting [Lemonade Server](https://lemonade-server.ai/) is experimental and not fully tested. Use the `openai` profile for reliable results.

## Makefile Targets

| Target | Description |
|--------|-------------|
| `make help` | Show available targets |
| `make up` | Build and start all services |
| `make down` | Stop services and remove volumes |
| `make restart` | Full rebuild cycle (down + up) |
| `make test` | Run entire Python test suite |
| `make test-unit` | Unit + integration tests with coverage |
| `make test-llm` | DeepEval LLM-as-judge tests only |
| `make test-deps` | Install test dependencies |
| `make openapi` | Export OpenAPI spec to `openapi.json` |
| `make docs` | Open Swagger UI in browser |
| `make test-e2e-openai` | E2E tests with OpenAI |
| `make test-e2e-local` | E2E tests with local LLM (experimental) |
| `make test-e2e-smoke` | Smoke E2E scenarios only |
| `make allure-report` | Generate and open Allure report |

## Development Story

This project was built step-by-step using AI-assisted coding in Cursor IDE, with each step captured as a git branch:

| Step | Branch | What happened | Files | Lines |
|------|--------|---------------|-------|-------|
| 0 | `intro` | Architecture plan created in Cursor Plan Mode | 1 | -- |
| 1 | `01_start_vibe_coding` | Full microservice codebase generated from plan | 30 | +712 |
| 2 | `02_weather_tool_implementation` | Weather tool + LangChain agent added | 11 | +499 |
| 3 | `03_automation_in_action_impl` | 46 tests: unit, integration, DeepEval + Makefile | 22 | +1,361 |
| 4 | `04_external_integration_impl` | OpenAPI enrichment + Swagger UI | 8 | +766 |
| 5 | `05_end_to_end_Java_tests` | Java Cucumber + Spring AI + Allure E2E framework | 137 | +2,214 |

**Total: ~5,500 lines across 208 files, built in approximately one day.**

Each step followed the same pattern:
1. **Plan** -- create a detailed plan in Cursor Plan Mode
2. **Implement** -- execute the plan with AI-assisted coding
3. **Verify** -- run tests, check results, commit

## Presentation

HTML slides for this demo are available at [`slides/index.html`](slides/index.html). Open directly in a browser or serve locally:

```bash
python3 -m http.server 8080 --directory slides
```

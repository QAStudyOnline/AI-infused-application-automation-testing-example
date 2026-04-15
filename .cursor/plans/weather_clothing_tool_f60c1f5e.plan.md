---
name: Weather Clothing Tool
overview: Transform the llm-agent-service from a simple chat relay into a LangChain tool-calling agent with a weather-based clothing recommendation tool powered by Open-Meteo API, including geocoding, an agent loop with retry logic, and an updated system prompt.
todos:
  - id: weather-tool
    content: "Create app/tools/weather_tool.py with LangChain @tool: geocoding + forecast via Open-Meteo, WMO code mapping, structured output"
    status: completed
  - id: system-prompt
    content: Update system_prompt.txt to instruct agent to use weather tool for clothing/wear questions
    status: completed
  - id: base-provider
    content: Add agent_completion abstract method to BaseLLMProvider
    status: completed
  - id: openai-provider
    content: Implement agent_completion in OpenAIProvider using create_tool_calling_agent + AgentExecutor
    status: completed
  - id: llm-service
    content: Modify LLMService to accept tools, dispatch to agent_completion, and implement retry loop
    status: completed
  - id: main-wiring
    content: Wire weather tool into LLMService in main.py startup
    status: completed
  - id: deps-config
    content: Add httpx to requirements.txt and agent settings to config.py
    status: completed
  - id: test-e2e
    content: Rebuild containers and test end-to-end via Telegram
    status: completed
isProject: false
---

# Weather-Based Clothing Recommendation Tool

## Current State

The `llm-agent-service` is a stateless chat relay: `LLMService` manages per-chat history and delegates to `OpenAIProvider`, which calls `ChatOpenAI.ainvoke(messages)` with no tool support. There is no agent loop, no tools, and no retry logic.

## Architecture After Changes

```mermaid
sequenceDiagram
    participant User as Telegram User
    participant Bot as telegram-bot-service
    participant API as FastAPI /chat
    participant Svc as LLMService
    participant Agent as AgentExecutor
    participant LLM as ChatOpenAI
    participant Tool as WeatherTool
    participant Geo as "Open-Meteo Geocoding"
    participant Wx as "Open-Meteo Forecast"

    User->>Bot: "What should I wear in Kyiv?"
    Bot->>API: POST /api/v1/chat
    API->>Svc: chat(request)
    Svc->>Agent: ainvoke(messages)
    Agent->>LLM: messages + tool schemas
    LLM-->>Agent: tool_call(get_weather_recommendation, city="Kyiv")
    Agent->>Tool: execute("Kyiv")
    Tool->>Geo: GET /v1/search?name=Kyiv
    Geo-->>Tool: lat=50.45, lon=30.52
    Tool->>Wx: GET /v1/forecast?lat=50.45&lon=30.52&current=...
    Wx-->>Tool: temp=18C, rain=0mm, wind=12km/h...
    Tool-->>Agent: formatted weather summary
    Agent->>LLM: messages + tool result
    LLM-->>Agent: "It's 18C and clear in Kyiv. Wear a light jacket..."
    Agent-->>Svc: final answer
    Svc-->>API: ChatResponse
    API-->>Bot: JSON
    Bot-->>User: "It's 18C and clear in Kyiv..."
```

## Implementation Plan

### 1. Create the Weather Tool -- `app/tools/weather_tool.py`

A single LangChain `@tool` that chains two Open-Meteo API calls:

- **Geocoding** -- `https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=en` returns `latitude`, `longitude`, `country`, `name`.
- **Forecast** -- `https://api.open-meteo.com/v1/forecast` with `current=temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,rain,snowfall,weather_code,cloud_cover,wind_speed_10m,wind_gusts_10m,is_day` and `daily=temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code,wind_speed_10m_max,uv_index_max` with `forecast_days=1&timezone=auto`.

The tool returns a structured text summary (city, country, current temp, feels-like, humidity, precipitation, wind, UV, weather description via WMO code mapping). No clothing recommendation in the tool itself -- that is left to the LLM.

**Tool description** (critical for high matching):
```
"Get current weather conditions and today's forecast for a given city name. "
"Use this tool whenever the user asks about weather, what to wear, clothing "
"recommendations, or packing advice for a specific location or city. "
"Returns temperature, feels-like temperature, humidity, precipitation, wind, "
"UV index, and weather description."
```

Tool input schema:
```python
class WeatherInput(BaseModel):
    city: str = Field(description="City name to get weather for, e.g. 'Paris', 'New York', 'Kyiv'")
```

Use `httpx.AsyncClient` for non-blocking HTTP requests inside the tool.

### 2. Update the System Prompt -- `system_prompt.txt`

```
You are a helpful assistant with access to a real-time weather tool.

When the user asks what to wear, what clothes to pack, or requests clothing
recommendations for a city or location, you MUST use the weather tool to fetch
current conditions before answering. Base your clothing advice on the actual
temperature, precipitation, wind, and UV data returned by the tool.

If the user mentions a city or location in the context of weather or clothing,
always call the weather tool first -- never guess the weather.
```

### 3. Refactor the Provider to Support Agent Execution

**[app/services/base_llm_provider.py](llm-agent-service/app/services/base_llm_provider.py)** -- Add an abstract `agent_completion` method alongside existing `chat_completion`:

```python
@abstractmethod
async def agent_completion(
    self, messages: list[BaseMessage], tools: list
) -> ChatResponse:
    ...
```

**[app/services/openai_provider.py](llm-agent-service/app/services/openai_provider.py)** -- Implement `agent_completion` using LangChain's `create_tool_calling_agent` + `AgentExecutor`:

```python
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

async def agent_completion(self, messages, tools):
    prompt = ChatPromptTemplate.from_messages([
        ("system", "{system_message}"),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder("agent_scratchpad"),
    ])
    agent = create_tool_calling_agent(self._llm, tools, prompt)
    executor = AgentExecutor(agent=agent, tools=tools, max_iterations=5)
    result = await executor.ainvoke({
        "system_message": <extracted from messages>,
        "chat_history": <history messages>,
        "input": <last human message>,
    })
    return ChatResponse(response=result["output"], ...)
```

### 4. Add Agent Loop with Retry in LLMService

**[app/services/llm_service.py](llm-agent-service/app/services/llm_service.py)** -- Modify `chat()` to:

1. Accept a `tools` list (injected at construction time).
2. If tools are available, call `provider.agent_completion(messages, tools)` instead of `provider.chat_completion(messages)`.
3. **Retry logic**: if `AgentExecutor` returns output that does not appear to have used the tool (e.g., the output is a generic "I don't have access to weather data" style response), re-invoke with a stronger nudge message appended ("Please use the available weather tool to answer this question.") up to `max_retries` (default 2).
4. Fall back to regular `chat_completion` if no tools are configured or the query is not tool-related.

### 5. Wire Everything in `main.py`

**[app/main.py](llm-agent-service/app/main.py)** -- In `startup()`:
1. Import and instantiate the weather tool.
2. Pass the tools list into `LLMService`.

### 6. Update Dependencies

**[requirements.txt](llm-agent-service/requirements.txt)** -- Add:
```
httpx>=0.28
```

`httpx` is needed for async HTTP calls in the weather tool. `langchain` already ships `AgentExecutor` and `create_tool_calling_agent`, so no new langchain packages are required.

### 7. Add Config Settings

**[app/config.py](llm-agent-service/app/config.py)** -- Add:
```python
max_agent_iterations: int = 5
max_agent_retries: int = 2
```

## Files Changed Summary

| File | Action |
|------|--------|
| `app/tools/__init__.py` | **Create** (empty) |
| `app/tools/weather_tool.py` | **Create** -- weather tool with geocoding + forecast |
| `system_prompt.txt` | **Modify** -- weather/clothing-aware prompt |
| `requirements.txt` | **Modify** -- add `httpx` |
| `app/config.py` | **Modify** -- add agent settings |
| `app/services/base_llm_provider.py` | **Modify** -- add `agent_completion` abstract method |
| `app/services/openai_provider.py` | **Modify** -- implement agent execution |
| `app/services/llm_service.py` | **Modify** -- agent dispatch + retry loop |
| `app/main.py` | **Modify** -- register weather tool |

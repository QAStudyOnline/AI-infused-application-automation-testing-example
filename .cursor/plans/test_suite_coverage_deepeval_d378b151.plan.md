---
name: Test Suite Coverage DeepEval
overview: Add a full test suite to llm-agent-service with unit tests (mocked external dependencies), integration tests (FastAPI TestClient with mocked APIs), LLM-as-judge evaluation via deepeval, and pytest-cov coverage reporting.
todos:
  - id: test-deps
    content: Create requirements-test.txt and pytest.ini with asyncio_mode, markers, and coverage config
    status: completed
  - id: test-fixtures
    content: Create tests/ directory structure and conftest.py with shared fixtures (mock geocoding, forecast, provider, app)
    status: completed
  - id: test-unit-weather
    content: Write tests/unit/test_weather_tool.py - 8 tests covering geocode, forecast, format, and full tool with mocked httpx
    status: completed
  - id: test-unit-service
    content: Write tests/unit/test_llm_service.py - 10 tests covering history, retry, rollback, tool dispatch with mocked provider
    status: completed
  - id: test-unit-provider
    content: Write tests/unit/test_openai_provider.py - 9 tests covering chat_completion, agent loop, tool calls with mocked ChatOpenAI
    status: completed
  - id: test-unit-routes
    content: Write tests/unit/test_routes.py - 7 tests covering all FastAPI endpoints with mocked LLMService
    status: completed
  - id: test-unit-schemas
    content: Write tests/unit/test_schemas.py - 4 tests for pydantic model validation
    status: completed
  - id: test-integration
    content: Write tests/integration/test_api_integration.py - 4 full-stack tests with FastAPI TestClient and mocked externals
    status: completed
  - id: test-deepeval
    content: Write tests/llm_eval/test_llm_quality.py - 4 deepeval GEval/AnswerRelevancy test cases for clothing recommendations
    status: completed
  - id: test-run-verify
    content: Run full test suite, verify all pass, confirm coverage report generation
    status: completed
isProject: false
---

# Test Suite: Unit, Integration, DeepEval LLM Evaluation, and Coverage

## Current State

There are zero tests, no pytest config, no test dependencies. All testing infrastructure must be created from scratch inside `llm-agent-service/`.

## Test Architecture

```mermaid
graph TD
    subgraph unitTests [Unit Tests - All external deps mocked]
        WT["test_weather_tool.py<br/>mock httpx"]
        LS["test_llm_service.py<br/>mock BaseLLMProvider"]
        OP["test_openai_provider.py<br/>mock ChatOpenAI"]
        RT["test_routes.py<br/>mock LLMService"]
        SC["test_schemas.py<br/>pydantic validation"]
    end

    subgraph integrationTests [Integration Tests - FastAPI TestClient]
        AI["test_api_integration.py<br/>mock OpenAI + httpx"]
    end

    subgraph llmEval [LLM-as-Judge via DeepEval]
        DE["test_llm_quality.py<br/>GEval + AnswerRelevancy"]
    end

    subgraph reporting [Reporting]
        COV["pytest-cov HTML + terminal"]
        DR["deepeval test report"]
    end

    unitTests --> COV
    integrationTests --> COV
    llmEval --> DR
```

## Directory Structure

All tests go inside `llm-agent-service/tests/`:

```
llm-agent-service/
  pytest.ini
  tests/
    __init__.py
    conftest.py
    unit/
      __init__.py
      test_weather_tool.py
      test_llm_service.py
      test_openai_provider.py
      test_routes.py
      test_schemas.py
    integration/
      __init__.py
      test_api_integration.py
    llm_eval/
      __init__.py
      test_llm_quality.py
```

## 1. Test Dependencies -- `requirements-test.txt`

A separate file to keep test deps out of production image:

```
pytest>=8.0
pytest-asyncio>=0.24
pytest-cov>=6.0
deepeval>=1.0
```

No additional packages needed -- `httpx` is already in production deps (needed by FastAPI TestClient and already present), `unittest.mock` is stdlib.

## 2. Pytest Configuration -- `pytest.ini`

```ini
[pytest]
asyncio_mode = auto
testpaths = tests
markers =
    llm_eval: LLM-as-judge evaluation tests (require OPENAI_API_KEY)
```

The `llm_eval` marker lets us run deepeval tests separately: `pytest -m llm_eval` or skip them: `pytest -m "not llm_eval"`.

## 3. Shared Fixtures -- `tests/conftest.py`

Central fixtures used by multiple test files:

- **`mock_geocoding_response`** -- dict matching Open-Meteo geocoding JSON for "Kyiv"
- **`mock_forecast_response`** -- dict matching Open-Meteo forecast JSON (cold weather: 5C, rain, wind)
- **`mock_forecast_response_hot`** -- hot weather variant (32C, clear, UV 9)
- **`mock_provider`** -- `AsyncMock` implementing `BaseLLMProvider` that returns a canned `ChatResponse`
- **`mock_llm_service`** -- pre-built `LLMService` with the mock provider
- **`test_app`** -- FastAPI `TestClient` with mocked startup

## 4. Unit Tests

### `test_weather_tool.py` -- Weather tool with mocked httpx

Mock `httpx.AsyncClient` using `unittest.mock.patch` to control geocoding and forecast responses.

| Test | What it verifies |
|------|-----------------|
| `test_geocode_success` | `_geocode("Kyiv")` returns correct lat/lon/name/country from mock |
| `test_geocode_city_not_found` | `_geocode("Xyzabc")` raises `ValueError` when API returns empty results |
| `test_geocode_http_error` | Raises on non-200 status |
| `test_fetch_forecast_success` | `_fetch_forecast(50.45, 30.52)` returns parsed JSON |
| `test_format_weather_cold` | `_format_weather()` includes correct temp, rain, WMO description |
| `test_format_weather_night` | Shows "Night" when `is_day=0` |
| `test_get_weather_recommendation_e2e` | Full tool call with both APIs mocked, returns formatted string |
| `test_get_weather_recommendation_api_failure` | Returns error string (not raises) on httpx failure |

Mocking strategy: `@patch("app.tools.weather_tool.httpx.AsyncClient")` to inject a mock that returns preset `Response` objects.

### `test_llm_service.py` -- LLMService with mocked provider

| Test | What it verifies |
|------|-----------------|
| `test_chat_appends_history` | After `chat()`, history has HumanMessage + AIMessage |
| `test_chat_trims_history` | With `max_context_messages=4`, old messages are dropped |
| `test_chat_no_tools_uses_chat_completion` | When `tools=[]`, calls `provider.chat_completion` |
| `test_chat_with_tools_uses_agent_completion` | When tools present, calls `provider.agent_completion` |
| `test_agent_retry_on_refusal` | When first response contains "I don't have access", retries with nudge |
| `test_agent_no_retry_on_good_response` | Good response returns immediately (attempt 1 only) |
| `test_agent_retry_appends_nudge` | On retry, last HumanMessage gets `_TOOL_NUDGE` appended |
| `test_chat_rollback_on_error` | On provider exception, user message is popped from history |
| `test_clear_history` | `clear_history()` removes chat |
| `test_looks_like_tool_refusal` | Static method matches all `_NO_TOOL_INDICATORS` |

Mocking strategy: `provider = AsyncMock(spec=BaseLLMProvider)` with `provider.agent_completion.return_value` / `side_effect` to control responses per call.

### `test_openai_provider.py` -- OpenAIProvider with mocked ChatOpenAI

| Test | What it verifies |
|------|-----------------|
| `test_chat_completion` | `ainvoke` returns content, usage is extracted |
| `test_agent_completion_no_tool_call` | Model returns text without tool_calls, returns immediately |
| `test_agent_completion_with_tool_call` | Model returns tool_call, tool executes, second call returns final text |
| `test_agent_completion_unknown_tool` | Unknown tool name produces error ToolMessage |
| `test_agent_completion_tool_exception` | Tool raises, error string is sent back as ToolMessage |
| `test_agent_completion_max_iterations` | Stops after `max_iterations` even if tool keeps being called |
| `test_agent_completion_accumulates_usage` | Token counts sum across iterations |
| `test_health_check_success` | Returns `True` when ainvoke succeeds |
| `test_health_check_failure` | Returns `False` when ainvoke raises |

Mocking strategy: `@patch.object(ChatOpenAI, "ainvoke")` and build `AIMessage` objects with `tool_calls` list and `response_metadata`.

### `test_routes.py` -- FastAPI routes with mocked LLMService

Use `httpx.AsyncClient` with `app` (or `TestClient`) and inject a mock `LLMService` via `init_router()`.

| Test | What it verifies |
|------|-----------------|
| `test_chat_success` | POST `/api/v1/chat` returns 200 with response |
| `test_chat_llm_failure` | Returns 502 when service raises |
| `test_clear_success` | POST `/api/v1/clear` returns cleared=true |
| `test_health_ok` | GET `/api/v1/health` returns status=ok |
| `test_health_degraded` | Returns status=degraded when provider unreachable |
| `test_models` | GET `/api/v1/models` returns model list |
| `test_service_not_initialized` | Returns 503 if `init_router()` was never called |

### `test_schemas.py` -- Pydantic model validation

| Test | What it verifies |
|------|-----------------|
| `test_chat_request_valid` | Valid payload parses correctly |
| `test_chat_request_missing_fields` | Missing `chat_id` or `message` raises ValidationError |
| `test_chat_response_defaults` | `usage` defaults to zero values |
| `test_usage_info_defaults` | All token counts default to 0 |

## 5. Integration Test -- `test_api_integration.py`

Full stack through FastAPI, mocking only external boundaries (OpenAI API and Open-Meteo HTTP). Uses `httpx.ASGITransport` with the real `app`.

| Test | What it verifies |
|------|-----------------|
| `test_full_chat_flow_with_weather_tool` | Sends clothing question, mocks OpenAI to produce tool_call then final answer, mocks httpx for weather API. Verifies the full chain returns a clothing recommendation. |
| `test_full_chat_flow_without_tool` | Regular question, mock OpenAI returns direct answer, no tool invoked. |
| `test_chat_then_clear_then_chat` | Verifies history is cleared between conversations. |
| `test_health_endpoint` | Real health endpoint with mocked LLM ping. |

Mocking strategy: `@patch("app.services.openai_provider.ChatOpenAI")` to mock the LLM, `@patch("app.tools.weather_tool.httpx.AsyncClient")` to mock weather APIs. The startup event wires real `LLMService` -> mocked provider -> mocked external calls.

## 6. DeepEval LLM-as-Judge -- `test_llm_quality.py`

Uses `deepeval` with `GEval` (custom criteria) and `AnswerRelevancyMetric` to evaluate the quality of clothing recommendations. Marked with `@pytest.mark.llm_eval` so they can be run separately.

These tests require a real `OPENAI_API_KEY` (for the judge LLM) but **mock the weather tool output** and **mock the agent response** to avoid calling the actual weather API. The test evaluates pre-collected input/output pairs.

```python
@pytest.mark.llm_eval
def test_cold_weather_clothing_advice():
    metric = GEval(
        name="ClothingRecommendationQuality",
        criteria=(
            "Given weather data showing cold, rainy conditions (5C, rain, wind), "
            "determine if the clothing recommendation is appropriate, practical, "
            "and mentions warm layers, waterproof outerwear, and closed shoes."
        ),
        evaluation_params=[LLMTestCaseParams.INPUT, LLMTestCaseParams.ACTUAL_OUTPUT],
        threshold=0.5,
    )
    test_case = LLMTestCase(
        input="What should I wear in Kyiv today?",
        actual_output=<pre-collected agent response for cold weather>,
    )
    assert_test(test_case, [metric])
```

| Test Case | Criteria |
|-----------|----------|
| Cold/rainy weather (5C) | Recommends warm layers, waterproof jacket, closed shoes |
| Hot/sunny weather (32C, UV 9) | Recommends light clothing, sunscreen, hat, sunglasses |
| Windy weather (25 km/h, 10C) | Mentions windbreaker or wind protection |
| Answer relevancy (generic) | Response is relevant to the user's clothing question |

Run with: `deepeval test run tests/llm_eval/test_llm_quality.py`

## 7. Coverage and Reporting

### Coverage via pytest-cov

```bash
# Run unit + integration tests with coverage (exclude llm_eval which needs real API)
pytest -m "not llm_eval" \
  --cov=app \
  --cov-report=term-missing \
  --cov-report=html:reports/coverage_html \
  --cov-config=pytest.ini \
  -v
```

Add to `pytest.ini`:
```ini
[coverage:run]
source = app
omit = app/main.py
```

`app/main.py` is excluded because it's the uvicorn entrypoint -- startup is tested via integration tests.

### DeepEval Report

```bash
# Run LLM eval tests and generate deepeval report
deepeval test run tests/llm_eval/test_llm_quality.py
```

DeepEval produces its own CLI report with pass/fail per metric and scores.

## 8. Execution Commands Summary

```bash
cd llm-agent-service

# Install test deps
pip install -r requirements-test.txt

# Run all unit + integration tests with coverage
pytest -m "not llm_eval" --cov=app --cov-report=term-missing --cov-report=html:reports/coverage_html -v

# Run LLM-as-judge evaluation (requires OPENAI_API_KEY)
deepeval test run tests/llm_eval/test_llm_quality.py

# Run everything
pytest --cov=app --cov-report=term-missing --cov-report=html:reports/coverage_html -v
```

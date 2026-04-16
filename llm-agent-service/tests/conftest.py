from unittest.mock import AsyncMock, MagicMock

import pytest

from app.api.schemas import ChatResponse, UsageInfo
from app.services.base_llm_provider import BaseLLMProvider
from app.services.llm_service import LLMService


@pytest.fixture
def mock_geocoding_response():
    return {
        "results": [
            {
                "name": "Kyiv",
                "country": "Ukraine",
                "latitude": 50.4547,
                "longitude": 30.5238,
            }
        ]
    }


@pytest.fixture
def mock_forecast_response():
    """Cold, rainy weather."""
    return {
        "current": {
            "temperature_2m": 5.0,
            "apparent_temperature": 1.2,
            "relative_humidity_2m": 88,
            "precipitation": 2.5,
            "rain": 2.5,
            "snowfall": 0.0,
            "weather_code": 61,
            "cloud_cover": 95,
            "wind_speed_10m": 18.0,
            "wind_gusts_10m": 32.0,
            "is_day": 1,
        },
        "daily": {
            "temperature_2m_max": [7.0],
            "temperature_2m_min": [2.0],
            "precipitation_sum": [8.5],
            "weather_code": [61],
            "wind_speed_10m_max": [35.0],
            "uv_index_max": [2.0],
        },
    }


@pytest.fixture
def mock_forecast_response_hot():
    """Hot, sunny weather."""
    return {
        "current": {
            "temperature_2m": 32.0,
            "apparent_temperature": 35.0,
            "relative_humidity_2m": 45,
            "precipitation": 0.0,
            "rain": 0.0,
            "snowfall": 0.0,
            "weather_code": 0,
            "cloud_cover": 5,
            "wind_speed_10m": 8.0,
            "wind_gusts_10m": 12.0,
            "is_day": 1,
        },
        "daily": {
            "temperature_2m_max": [34.0],
            "temperature_2m_min": [22.0],
            "precipitation_sum": [0.0],
            "weather_code": [0],
            "wind_speed_10m_max": [15.0],
            "uv_index_max": [9.0],
        },
    }


def _make_chat_response(text: str = "Test response") -> ChatResponse:
    return ChatResponse(
        chat_id="",
        response=text,
        model="test-model",
        usage=UsageInfo(prompt_tokens=10, completion_tokens=5, total_tokens=15),
    )


@pytest.fixture
def mock_provider():
    provider = AsyncMock(spec=BaseLLMProvider)
    provider.chat_completion.return_value = _make_chat_response()
    provider.agent_completion.return_value = _make_chat_response()
    provider.list_models.return_value = ["test-model"]
    provider.health_check.return_value = True
    return provider


@pytest.fixture
def mock_llm_service(mock_provider):
    return LLMService(
        provider=mock_provider,
        model="test-model",
        default_system_prompt="You are a test assistant.",
        max_context_messages=20,
    )


@pytest.fixture
def mock_llm_service_with_tools(mock_provider):
    fake_tool = MagicMock()
    fake_tool.name = "get_weather_recommendation"
    return LLMService(
        provider=mock_provider,
        model="test-model",
        default_system_prompt="You are a test assistant.",
        max_context_messages=20,
        tools=[fake_tool],
        max_agent_iterations=5,
        max_agent_retries=2,
    )


@pytest.fixture
def make_chat_response():
    return _make_chat_response

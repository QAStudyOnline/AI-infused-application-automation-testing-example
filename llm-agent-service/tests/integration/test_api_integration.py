from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage

from app.api import routes


def _ai_message(content="", tool_calls=None, usage=None):
    msg = MagicMock(spec=AIMessage)
    msg.content = content
    msg.tool_calls = tool_calls or []
    msg.response_metadata = {
        "token_usage": usage or {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
        "model_name": "gpt-4o-mini",
    }
    return msg


@pytest.fixture(autouse=True)
def _reset_routes():
    original = routes._llm_service
    routes._llm_service = None
    yield
    routes._llm_service = original


def _mock_httpx_response(json_data, status_code=200):
    resp = MagicMock()
    resp.status_code = status_code
    resp.json.return_value = json_data
    resp.raise_for_status = MagicMock()
    return resp


@pytest.fixture
def geocoding_json():
    return {
        "results": [
            {"name": "Kyiv", "country": "Ukraine", "latitude": 50.45, "longitude": 30.52}
        ]
    }


@pytest.fixture
def forecast_json():
    return {
        "current": {
            "temperature_2m": 14.0, "apparent_temperature": 11.0,
            "relative_humidity_2m": 65, "precipitation": 0.0,
            "rain": 0.0, "snowfall": 0.0, "weather_code": 3,
            "cloud_cover": 80, "wind_speed_10m": 12.0,
            "wind_gusts_10m": 20.0, "is_day": 1,
        },
        "daily": {
            "temperature_2m_max": [16.0], "temperature_2m_min": [8.0],
            "precipitation_sum": [0.0], "weather_code": [3],
            "wind_speed_10m_max": [25.0], "uv_index_max": [4.0],
        },
    }


def test_full_chat_flow_with_weather_tool(geocoding_json, forecast_json):
    tool_call_response = _ai_message(
        content="",
        tool_calls=[{"name": "get_weather_recommendation", "args": {"city": "Kyiv"}, "id": "c1"}],
    )
    final_response = _ai_message(content="Wear a light jacket in Kyiv today.")

    mock_httpx_client = AsyncMock()
    mock_httpx_client.__aenter__ = AsyncMock(return_value=mock_httpx_client)
    mock_httpx_client.__aexit__ = AsyncMock(return_value=False)
    mock_httpx_client.get = AsyncMock(side_effect=[
        _mock_httpx_response(geocoding_json),
        _mock_httpx_response(forecast_json),
    ])

    mock_llm = AsyncMock()
    mock_bound = AsyncMock()
    mock_bound.ainvoke = AsyncMock(side_effect=[tool_call_response, final_response])
    mock_llm.bind_tools = MagicMock(return_value=mock_bound)
    mock_llm.ainvoke = AsyncMock(return_value=_ai_message("pong"))

    with (
        patch("app.services.openai_provider.ChatOpenAI", return_value=mock_llm),
        patch("app.tools.weather_tool.httpx.AsyncClient", return_value=mock_httpx_client),
    ):
        from app.main import app

        with TestClient(app, raise_server_exceptions=False) as client:
            resp = client.post(
                "/api/v1/chat",
                json={"chat_id": "int-1", "message": "What should I wear in Kyiv?"},
            )

    assert resp.status_code == 200
    data = resp.json()
    assert "jacket" in data["response"].lower() or "Kyiv" in data["response"]


def test_full_chat_flow_without_tool():
    direct_response = _ai_message(content="2+2 is 4.")

    mock_llm = AsyncMock()
    mock_bound = AsyncMock()
    mock_bound.ainvoke = AsyncMock(return_value=direct_response)
    mock_llm.bind_tools = MagicMock(return_value=mock_bound)
    mock_llm.ainvoke = AsyncMock(return_value=_ai_message("pong"))

    with patch("app.services.openai_provider.ChatOpenAI", return_value=mock_llm):
        from app.main import app

        with TestClient(app, raise_server_exceptions=False) as client:
            resp = client.post(
                "/api/v1/chat",
                json={"chat_id": "int-2", "message": "What is 2+2?"},
            )

    assert resp.status_code == 200
    assert "4" in resp.json()["response"]


def test_chat_then_clear_then_chat():
    response1 = _ai_message(content="First answer")
    response2 = _ai_message(content="Second answer")

    mock_llm = AsyncMock()
    mock_bound = AsyncMock()
    mock_bound.ainvoke = AsyncMock(side_effect=[response1, response2])
    mock_llm.bind_tools = MagicMock(return_value=mock_bound)
    mock_llm.ainvoke = AsyncMock(return_value=_ai_message("pong"))

    with patch("app.services.openai_provider.ChatOpenAI", return_value=mock_llm):
        from app.main import app

        with TestClient(app, raise_server_exceptions=False) as client:
            r1 = client.post("/api/v1/chat", json={"chat_id": "int-3", "message": "Hello"})
            assert r1.status_code == 200

            rc = client.post("/api/v1/clear", json={"chat_id": "int-3"})
            assert rc.status_code == 200
            assert rc.json()["cleared"] is True

            r2 = client.post("/api/v1/chat", json={"chat_id": "int-3", "message": "Hi again"})
            assert r2.status_code == 200


def test_health_endpoint():
    mock_llm = AsyncMock()
    mock_llm.ainvoke = AsyncMock(return_value=_ai_message("pong"))
    mock_llm.bind_tools = MagicMock(return_value=mock_llm)

    with patch("app.services.openai_provider.ChatOpenAI", return_value=mock_llm):
        from app.main import app

        with TestClient(app, raise_server_exceptions=False) as client:
            resp = client.get("/api/v1/health")

    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"

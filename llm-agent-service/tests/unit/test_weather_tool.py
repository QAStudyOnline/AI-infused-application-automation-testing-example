from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from app.tools.weather_tool import (
    _fetch_forecast,
    _format_weather,
    _geocode,
    get_weather_recommendation,
)


def _mock_response(json_data, status_code=200):
    resp = MagicMock(spec=httpx.Response)
    resp.status_code = status_code
    resp.json.return_value = json_data
    resp.raise_for_status = MagicMock()
    if status_code >= 400:
        resp.raise_for_status.side_effect = httpx.HTTPStatusError(
            "error", request=MagicMock(), response=resp
        )
    return resp


@pytest.fixture
def patched_httpx_client():
    """Yields a helper that patches httpx.AsyncClient and returns the mock client."""

    def _patch(responses):
        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.get = AsyncMock(side_effect=responses)
        patcher = patch("app.tools.weather_tool.httpx.AsyncClient", return_value=mock_client)
        return patcher, mock_client

    return _patch


async def test_geocode_success(mock_geocoding_response, patched_httpx_client):
    patcher, mock_client = patched_httpx_client([
        _mock_response(mock_geocoding_response),
    ])
    with patcher:
        result = await _geocode("Kyiv")

    assert result["name"] == "Kyiv"
    assert result["country"] == "Ukraine"
    assert result["latitude"] == 50.4547
    assert result["longitude"] == 30.5238


async def test_geocode_city_not_found(patched_httpx_client):
    patcher, _ = patched_httpx_client([
        _mock_response({"results": None}),
    ])
    with patcher:
        with pytest.raises(ValueError, match="not found"):
            await _geocode("Xyzabc")


async def test_geocode_http_error(patched_httpx_client):
    patcher, _ = patched_httpx_client([
        _mock_response({}, status_code=500),
    ])
    with patcher:
        with pytest.raises(httpx.HTTPStatusError):
            await _geocode("Kyiv")


async def test_fetch_forecast_success(mock_forecast_response, patched_httpx_client):
    patcher, _ = patched_httpx_client([
        _mock_response(mock_forecast_response),
    ])
    with patcher:
        result = await _fetch_forecast(50.45, 30.52)

    assert result["current"]["temperature_2m"] == 5.0
    assert result["daily"]["uv_index_max"] == [2.0]


def test_format_weather_cold(mock_forecast_response):
    location = {"name": "Kyiv", "country": "Ukraine"}
    result = _format_weather(location, mock_forecast_response)

    assert "Kyiv, Ukraine" in result
    assert "5.0°C" in result
    assert "1.2°C" in result
    assert "Slight rain" in result
    assert "Day" in result
    assert "18.0 km/h" in result
    assert "2.5 mm" in result


def test_format_weather_night():
    location = {"name": "London", "country": "UK"}
    forecast = {
        "current": {
            "temperature_2m": 8.0,
            "apparent_temperature": 5.0,
            "relative_humidity_2m": 70,
            "precipitation": 0.0,
            "rain": 0.0,
            "snowfall": 0.0,
            "weather_code": 2,
            "cloud_cover": 50,
            "wind_speed_10m": 10.0,
            "wind_gusts_10m": 15.0,
            "is_day": 0,
        },
        "daily": {
            "temperature_2m_max": [12.0],
            "temperature_2m_min": [6.0],
            "precipitation_sum": [0.0],
            "weather_code": [2],
            "wind_speed_10m_max": [20.0],
            "uv_index_max": [3.0],
        },
    }
    result = _format_weather(location, forecast)

    assert "Night" in result
    assert "London, UK" in result
    assert "Partly cloudy" in result


async def test_get_weather_recommendation_e2e(
    mock_geocoding_response, mock_forecast_response, patched_httpx_client
):
    patcher, _ = patched_httpx_client([
        _mock_response(mock_geocoding_response),
        _mock_response(mock_forecast_response),
    ])
    with patcher:
        result = await get_weather_recommendation.ainvoke({"city": "Kyiv"})

    assert "Kyiv" in result
    assert "5.0°C" in result


async def test_get_weather_recommendation_api_failure(patched_httpx_client):
    patcher, _ = patched_httpx_client([
        _mock_response({}, status_code=500),
    ])
    with patcher:
        result = await get_weather_recommendation.ainvoke({"city": "Kyiv"})

    assert "Failed to fetch weather data" in result

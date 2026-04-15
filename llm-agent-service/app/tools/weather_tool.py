import logging

import httpx
from langchain_core.tools import tool
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

_GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

_CURRENT_PARAMS = (
    "temperature_2m,apparent_temperature,relative_humidity_2m,"
    "precipitation,rain,snowfall,weather_code,cloud_cover,"
    "wind_speed_10m,wind_gusts_10m,is_day"
)
_DAILY_PARAMS = (
    "temperature_2m_max,temperature_2m_min,precipitation_sum,"
    "weather_code,wind_speed_10m_max,uv_index_max"
)

WMO_DESCRIPTIONS: dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


class WeatherInput(BaseModel):
    city: str = Field(
        description="City name to get weather for, e.g. 'Paris', 'New York', 'Kyiv'"
    )


async def _geocode(city: str) -> dict:
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(
            _GEOCODING_URL,
            params={"name": city, "count": 1, "language": "en", "format": "json"},
        )
        resp.raise_for_status()
        data = resp.json()

    results = data.get("results")
    if not results:
        raise ValueError(f"City '{city}' not found. Please check the spelling.")

    loc = results[0]
    return {
        "name": loc.get("name", city),
        "country": loc.get("country", "Unknown"),
        "latitude": loc["latitude"],
        "longitude": loc["longitude"],
    }


async def _fetch_forecast(latitude: float, longitude: float) -> dict:
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(
            _FORECAST_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": _CURRENT_PARAMS,
                "daily": _DAILY_PARAMS,
                "forecast_days": 1,
                "timezone": "auto",
            },
        )
        resp.raise_for_status()
        return resp.json()


def _format_weather(location: dict, forecast: dict) -> str:
    current = forecast.get("current", {})
    daily = forecast.get("daily", {})

    wmo_code = current.get("weather_code", -1)
    weather_desc = WMO_DESCRIPTIONS.get(wmo_code, f"Unknown (code {wmo_code})")
    is_day = "Day" if current.get("is_day", 1) else "Night"

    daily_wmo = (daily.get("weather_code") or [None])[0]
    daily_desc = WMO_DESCRIPTIONS.get(daily_wmo, "N/A") if daily_wmo is not None else "N/A"

    lines = [
        f"Weather for {location['name']}, {location['country']}:",
        f"  Current conditions ({is_day}):",
        f"    Temperature: {current.get('temperature_2m')}°C",
        f"    Feels like:  {current.get('apparent_temperature')}°C",
        f"    Humidity:     {current.get('relative_humidity_2m')}%",
        f"    Weather:      {weather_desc}",
        f"    Cloud cover:  {current.get('cloud_cover')}%",
        f"    Wind:         {current.get('wind_speed_10m')} km/h (gusts {current.get('wind_gusts_10m')} km/h)",
        f"    Precipitation:{current.get('precipitation')} mm",
        f"    Rain:         {current.get('rain')} mm",
        f"    Snowfall:     {current.get('snowfall')} cm",
        f"  Today's forecast:",
        f"    High: {(daily.get('temperature_2m_max') or [None])[0]}°C",
        f"    Low:  {(daily.get('temperature_2m_min') or [None])[0]}°C",
        f"    Precipitation sum: {(daily.get('precipitation_sum') or [None])[0]} mm",
        f"    Max wind: {(daily.get('wind_speed_10m_max') or [None])[0]} km/h",
        f"    UV index max: {(daily.get('uv_index_max') or [None])[0]}",
        f"    Overall: {daily_desc}",
    ]
    return "\n".join(lines)


@tool("get_weather_recommendation", args_schema=WeatherInput)
async def get_weather_recommendation(city: str) -> str:
    """Get current weather conditions and today's forecast for a given city name.
    Use this tool whenever the user asks about weather, what to wear, clothing
    recommendations, or packing advice for a specific location or city.
    Returns temperature, feels-like temperature, humidity, precipitation, wind,
    UV index, and weather description."""
    try:
        location = await _geocode(city)
        forecast = await _fetch_forecast(location["latitude"], location["longitude"])
        return _format_weather(location, forecast)
    except ValueError:
        raise
    except Exception as exc:
        logger.error("Weather tool failed for city=%s: %s", city, exc)
        return f"Failed to fetch weather data for '{city}': {exc}"

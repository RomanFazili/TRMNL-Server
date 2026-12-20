"""Hourly forecast from Open-Meteo."""

import json
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from app.config import settings
from app.sources.http import download

# One hour extra, because each rain value covers the hour before its timestamp.
FORECAST_URL = (
    "https://api.open-meteo.com/v1/forecast?latitude={}&longitude={}"
    "&hourly=temperature_2m,precipitation&forecast_hours=25&timeformat=unixtime"
)


@dataclass
class HourlyWeather:
    time: datetime
    temperature: float
    rain_mm: float


async def fetch_weather() -> list[HourlyWeather] | None:
    """Forecast for the next 24 hours, starting at the current hour."""
    data = await download(FORECAST_URL.format(settings.latitude, settings.longitude))
    return parse_forecast(json.loads(data), settings.timezone) if data else None


def parse_forecast(data: dict, timezone: ZoneInfo) -> list[HourlyWeather]:
    hourly = data["hourly"]
    rain_in_hour = hourly["precipitation"][1:]
    return [
        HourlyWeather(datetime.fromtimestamp(timestamp, timezone), temperature, rain)
        for timestamp, temperature, rain in zip(
            hourly["time"], hourly["temperature_2m"], rain_in_hour, strict=False
        )
    ]

"""Weather from Open-Meteo."""

import json
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from app.config import settings
from app.sources.http import download

# One hour extra, because each rain value covers the hour before its timestamp.
FORECAST_URL = (
    "https://api.open-meteo.com/v1/forecast?latitude={}&longitude={}&timezone={}"
    "&current=temperature_2m,weather_code,is_day&hourly=temperature_2m,precipitation"
    "&daily=weather_code,temperature_2m_max,temperature_2m_min"
    "&forecast_hours=25&forecast_days=2&timeformat=unixtime"
)


@dataclass
class HourlyWeather:
    time: datetime
    temperature: float
    rain_mm: float


@dataclass
class Weather:
    """The weather now, per hour and tomorrow. Codes are WMO weather codes."""

    temperature: float
    code: int
    night: bool
    hours: list[HourlyWeather]
    tomorrow_code: int
    tomorrow_high: float
    tomorrow_low: float


async def fetch_weather() -> Weather | None:
    """The weather now, for the next 24 hours and tomorrow."""
    url = FORECAST_URL.format(settings.latitude, settings.longitude, settings.timezone)
    data = await download(url)
    return parse_weather(json.loads(data), settings.timezone) if data else None


def parse_weather(data: dict, timezone: ZoneInfo) -> Weather:
    current, hourly, daily = data["current"], data["hourly"], data["daily"]
    rain_in_hour = hourly["precipitation"][1:]
    return Weather(
        temperature=current["temperature_2m"],
        code=current["weather_code"],
        night=not current["is_day"],
        hours=[
            HourlyWeather(datetime.fromtimestamp(timestamp, timezone), temperature, rain)
            for timestamp, temperature, rain in zip(
                hourly["time"], hourly["temperature_2m"], rain_in_hour, strict=False
            )
        ],
        tomorrow_code=daily["weather_code"][1],
        tomorrow_high=daily["temperature_2m_max"][1],
        tomorrow_low=daily["temperature_2m_min"][1],
    )

from dataclasses import dataclass
from datetime import datetime, timedelta

TEMPERATURES = [4, 4, 3, 3, 3, 4, 5, 6, 7, 9, 10, 11, 12, 12, 11, 10, 9, 8, 7, 6, 6, 5, 5, 4]
RAIN = [0] * 6 + [0.2, 0.6, 1.4, 2.1, 1.2, 0.4] + [0] * 4 + [0.3, 0.9, 1.6, 0.8, 0.2] + [0] * 3


@dataclass
class HourlyWeather:
    time: datetime
    temperature: float
    rain_mm: float


async def fetch_weather(now: datetime) -> list[HourlyWeather]:
    """Forecast for the next 24 hours, starting at the current hour."""
    start = now.replace(minute=0, second=0, microsecond=0)
    hours = [start + timedelta(hours=i) for i in range(24)]
    return [HourlyWeather(t, TEMPERATURES[t.hour], RAIN[t.hour]) for t in hours]

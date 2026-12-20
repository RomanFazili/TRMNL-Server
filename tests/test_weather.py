from zoneinfo import ZoneInfo

import pytest

from app.charts import rain_height, temperature_levels
from app.icons import weather_icon, weather_name
from app.sources.weather import parse_weather


def test_rain_belongs_to_the_hour_before_its_timestamp():
    data = {
        "current": {"temperature_2m": 9.2, "weather_code": 3, "is_day": 1},
        "hourly": {
            "time": [1766239200, 1766242800, 1766246400],  # 15:00, 16:00 and 17:00
            "temperature_2m": [9.0, 8.7, 8.8],
            "precipitation": [0.0, 1.4, 0.2],
        },
        "daily": {
            "weather_code": [61, 2],
            "temperature_2m_max": [9.3, 8.1],
            "temperature_2m_min": [6.5, 3.4],
        },
    }
    weather = parse_weather(data, ZoneInfo("Europe/Amsterdam"))
    assert [(h.time.hour, h.temperature, h.rain_mm) for h in weather.hours] == [
        (15, 9.0, 1.4),
        (16, 8.7, 0.2),
    ]
    assert (weather.tomorrow_code, weather.tomorrow_high, weather.tomorrow_low) == (2, 8.1, 3.4)


def test_rain_levels_are_equally_tall():
    assert [rain_height(mm) for mm in (0, 0.5, 1, 2.5, 4, 8, 50)] == [0, 0.5, 1, 1.5, 2, 3, 3]


@pytest.mark.parametrize(
    ("low", "high", "levels"),
    [
        (3.2, 9.4, [4, 6, 8]),
        (-3, 4, [0]),
        (6.5, 9.3, [7, 8, 9]),
        (14, 27, [15, 20, 25]),
        (7.1, 7.6, []),
    ],
)
def test_dry_days_get_round_temperatures(low, high, levels):
    assert temperature_levels(low, high) == levels


def test_every_weather_code_has_an_icon():
    assert all(weather_icon(code, 64) for code in range(100))
    assert [weather_name(code) for code in (0, 2, 45, 61, 75, 80, 95)] == [
        "Clear",
        "Partly cloudy",
        "Fog",
        "Rain",
        "Snow",
        "Showers",
        "Thunderstorm",
    ]

from zoneinfo import ZoneInfo

from app.charts import rain_height
from app.sources.weather import parse_forecast


def test_rain_belongs_to_the_hour_before_its_timestamp():
    data = {
        "hourly": {
            "time": [1766239200, 1766242800, 1766246400],  # 15:00, 16:00 and 17:00
            "temperature_2m": [9.0, 8.7, 8.8],
            "precipitation": [0.0, 1.4, 0.2],
        }
    }
    forecast = parse_forecast(data, ZoneInfo("Europe/Amsterdam"))
    assert [(h.time.hour, h.temperature, h.rain_mm) for h in forecast] == [
        (15, 9.0, 1.4),
        (16, 8.7, 0.2),
    ]


def test_rain_levels_are_equally_tall():
    assert [rain_height(mm) for mm in (0, 0.5, 1, 2.5, 4, 8, 50)] == [0, 0.5, 1, 1.5, 2, 3, 3]

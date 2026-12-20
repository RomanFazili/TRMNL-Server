"""Small SVG charts that stay sharp on a four-grey e-paper screen."""

from datetime import datetime, timedelta

from markupsafe import Markup

from app.sources.gym import HourlyBusyness
from app.sources.sleep import Night
from app.sources.weather import HourlyWeather

BLACK, LIGHT_GREY = "#000", "#aaa"

# Upper limit of each rain level, in mm per hour. Heavier rain fills the chart.
RAIN_LEVELS = (("Light", 1), ("Medium", 4), ("Heavy", 8))


def _text(x: float, y: float, text: str, anchor: str = "middle") -> str:
    return f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}">{text}</text>'


def _bar(x: float, bottom: float, width: float, height: float, fill: str) -> str:
    return (
        f'<rect x="{x:.0f}" y="{bottom - height:.0f}" width="{width:.0f}" '
        f'height="{height:.0f}" fill="{fill}"/>'
    )


def _line(x1: float, x2: float, y: float) -> str:
    return f'<path d="M{x1:.0f} {y:.0f}H{x2:.0f}" stroke="{BLACK}" stroke-width="2"/>'


def _dotted_line(x1: float, x2: float, y: float) -> str:
    return (
        f'<path d="M{x1:.0f} {y:.0f}H{x2:.0f}" stroke="{BLACK}" stroke-width="2" '
        'stroke-dasharray="2 6"/>'
    )


def _svg(width: int, height: int, parts: list[str]) -> Markup:
    return Markup(
        f'<svg class="chart" width="{width}" height="{height}" shape-rendering="crispEdges">'
        f"{''.join(parts)}</svg>"
    )


def rain_height(rain_mm: float) -> float:
    """Height in rain levels, which are drawn equally tall: 1.5 is halfway through Medium."""
    lower = 0
    for i, (_, upper) in enumerate(RAIN_LEVELS):
        if rain_mm <= upper:
            return i + (rain_mm - lower) / (upper - lower)
        lower = upper
    return len(RAIN_LEVELS)


def weather_chart(forecast: list[HourlyWeather], width: int = 360, height: int = 270) -> Markup:
    """Temperature line above rain bars, sharing one time axis."""
    line_top, line_bottom = 28, 130
    rain_top, rain_bottom = 172, height - 24
    left = 64  # Space for the names of the rain levels.
    slot = (width - left) / len(forecast)

    temperatures = [hour.temperature for hour in forecast]
    low, high = min(temperatures), max(temperatures)
    scale = (line_bottom - line_top) / max(high - low, 1)
    points = [
        (left + slot * (i + 0.5), line_bottom - (temperature - low) * scale)
        for i, temperature in enumerate(temperatures)
    ]
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    parts = [
        f'<polyline points="{path}" fill="none" stroke="{BLACK}" stroke-width="4" '
        'stroke-linejoin="round" shape-rendering="geometricPrecision"/>'
    ]
    for value, offset in ((high, -10), (low, 24)):
        x, y = points[temperatures.index(value)]
        parts.append(_text(min(max(x, left + 16), width - 16), y + offset, f"{value:.0f}°"))

    level_height = (rain_bottom - rain_top) / len(RAIN_LEVELS)
    for i, (name, _) in enumerate(RAIN_LEVELS):
        level_bottom = rain_bottom - i * level_height
        parts.append(_text(0, level_bottom - level_height / 2 + 6, name, "start"))
        if i:
            parts.append(_dotted_line(left, width, level_bottom))
    for i, hour in enumerate(forecast):
        x = left + slot * i
        if hour.rain_mm:
            bar_height = max(rain_height(hour.rain_mm) * level_height, 3)
            parts.append(_bar(x + 2, rain_bottom, slot - 4, bar_height, BLACK))
        if hour.time.hour % 4 == 0 and 0 < i < len(forecast) - 1:
            parts.append(_text(x + slot / 2, height - 4, f"{hour.time:%H}"))
    parts.append(_line(left, width, rain_bottom))
    return _svg(width, height, parts)


def busyness_chart(
    hours: list[HourlyBusyness], current_hour: int, width: int = 740, height: int = 330
) -> Markup:
    """One bar per hour, with the current hour in black."""
    top, bottom = 24, height - 26
    slot = width / len(hours)
    parts = []
    for i, hour in enumerate(hours):
        bar_height = hour.percent / 100 * (bottom - top)
        center = slot * (i + 0.5)
        fill = BLACK if hour.hour == current_hour else LIGHT_GREY
        parts.append(_bar(slot * i + 4, bottom, slot - 8, bar_height, fill))
        parts.append(_text(center, bottom - bar_height - 6, str(hour.percent)))
        parts.append(_text(center, height - 4, f"{hour.hour:02d}"))
    parts.append(_line(0, width, bottom))
    return _svg(width, height, parts)


def sleep_chart(night: Night, width: int = 740, height: int = 270) -> Markup:
    """One row per sleep stage, with its total time on the right."""
    left, right, bottom = 70, width - 100, height - 26
    row = bottom / 4
    scale = (right - left) / (night.end - night.start).total_seconds()

    def x(time: datetime) -> float:
        return left + (time - night.start).total_seconds() * scale

    parts = []
    for i, name in enumerate(("Awake", "REM", "Light", "Deep")):
        stages = [stage for stage in night.stages if stage.name == name.upper()]
        row_bottom = row * (i + 1)
        for stage in stages:
            bar_width = max(x(stage.end) - x(stage.start), 2)
            parts.append(_bar(x(stage.start), row_bottom - 8, bar_width, row - 16, BLACK))
        minutes = sum((stage.end - stage.start).total_seconds() for stage in stages) // 60
        parts.append(_text(0, row_bottom - row / 2 + 6, name, "start"))
        total = f"{minutes // 60:.0f} h {minutes % 60:.0f} min"
        parts.append(_text(width, row_bottom - row / 2 + 6, total, "end"))

    parts.append(_line(left, right, bottom))
    hour = night.start.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    while hour < night.end:
        parts.append(_text(x(hour), height - 4, f"{hour:%H}"))
        hour += timedelta(hours=1)
    return _svg(width, height, parts)

"""Fetches the data for a screen and turns it into HTML."""

import asyncio
from datetime import date, datetime, timedelta
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.charts import busyness_chart, sleep_chart, weather_chart
from app.dutch import dutch
from app.icons import weather_icon, weather_name
from app.navigation import Screen
from app.pixels import pixel_art
from app.sources.battery import fetch_batteries
from app.sources.calendar import fetch_events
from app.sources.gym import fetch_busyness
from app.sources.metro import fetch_departures
from app.sources.sleep import fetch_night
from app.sources.weather import fetch_weather

templates = Environment(
    loader=FileSystemLoader(Path(__file__).parent / "templates"),
    autoescape=select_autoescape(),
    trim_blocks=True,
    lstrip_blocks=True,
)
templates.filters["dutch"] = dutch
templates.globals.update(weather_icon=weather_icon, weather_name=weather_name, pixel_art=pixel_art)


def day_label(day: date, today: date) -> str:
    if day <= today:  # Earlier days are events that are still going on.
        return dutch("Today")
    if day == today + timedelta(days=1):
        return dutch("Tomorrow")
    return dutch(f"{day:%A} {day.day} {day:%B}")


async def _home(now: datetime) -> dict:
    weather, events, batteries = await asyncio.gather(
        fetch_weather(), fetch_events(now), fetch_batteries(now)
    )
    return {
        "weather": weather,
        "chart": weather_chart(weather.hours) if weather else None,
        "calendar_available": events is not None,
        "events": [(day_label(event.start.date(), now.date()), event) for event in events or []],
        "batteries": batteries,
    }


async def _metro(now: datetime) -> dict:
    return {"departures": await fetch_departures(now)}


async def _gym(now: datetime) -> dict:
    return {"chart": busyness_chart(await fetch_busyness(), now.hour)}


async def _sleep(now: datetime) -> dict:
    night = await fetch_night()
    return {"night": night, "chart": sleep_chart(night) if night and night.stages else None}


CONTEXT = {Screen.HOME: _home, Screen.METRO: _metro, Screen.GYM: _gym, Screen.SLEEP: _sleep}


async def build_page(screen: Screen, now: datetime) -> str:
    """HTML for one screen, without the surrounding document."""
    context = await CONTEXT[screen](now)
    return templates.get_template(f"{screen}.html").render(now=now, **context)


def build_document(body: str = "") -> str:
    """A full HTML document that loads TRMNL Framework around the given screen."""
    return templates.get_template("document.html").render(body=body)

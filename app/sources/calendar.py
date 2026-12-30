"""The next events from one or more iCal links."""

import asyncio
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, tzinfo
from itertools import chain

import recurring_ical_events
from icalendar import Calendar

from app.config import settings
from app.sources.http import download

LOOKAHEAD = timedelta(days=60)


@dataclass
class Event:
    title: str
    start: datetime
    end: datetime
    all_day: bool


async def fetch_events(now: datetime, limit: int = 3) -> list[Event] | None:
    """The next events of all calendars, soonest first, or None if none can be reached."""
    urls = settings.calendar_url.replace("webcal://", "https://").split(",")
    contents = await asyncio.gather(*(download(url.strip()) for url in urls))
    calendars = [parse_events(content, now) for content in contents if content is not None]
    if not calendars:
        return None
    return sorted(chain(*calendars), key=lambda event: event.start)[:limit]


def parse_events(content: bytes, now: datetime) -> list[Event]:
    calendar = Calendar.from_ical(content)
    occurrences = recurring_ical_events.of(calendar).between(now, now + LOOKAHEAD)
    return [
        Event(
            title=str(occurrence["SUMMARY"]),
            start=_to_local(occurrence.start, now.tzinfo),
            end=_to_local(occurrence.end, now.tzinfo),
            all_day=not isinstance(occurrence.start, datetime),
        )
        for occurrence in occurrences
    ]


def _to_local(moment: date, timezone: tzinfo) -> datetime:
    if isinstance(moment, datetime):
        return moment.astimezone(timezone)
    return datetime.combine(moment, time(), timezone)  # All-day events only have a date.

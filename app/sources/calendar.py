"""The next events from an iCal link."""

import logging
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, tzinfo

import httpx
import recurring_ical_events
from icalendar import Calendar

from app.config import settings

LOOKAHEAD = timedelta(days=60)

logger = logging.getLogger("uvicorn.error")


@dataclass
class Event:
    title: str
    start: datetime
    end: datetime
    all_day: bool


async def fetch_events(now: datetime, limit: int = 3) -> list[Event] | None:
    """The next events, soonest first, or None if the calendar cannot be reached."""
    url = settings.calendar_url.replace("webcal://", "https://")
    try:
        async with httpx.AsyncClient(timeout=5, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
    except httpx.HTTPError as error:
        # Log only the type, because the message contains the private link.
        logger.warning("calendar unavailable: %s", type(error).__name__)
        return None
    return parse_events(response.content, now)[:limit]


def parse_events(content: bytes, now: datetime) -> list[Event]:
    calendar = Calendar.from_ical(content)
    occurrences = recurring_ical_events.of(calendar).between(now, now + LOOKAHEAD)
    events = [
        Event(
            title=str(occurrence["SUMMARY"]),
            start=_to_local(occurrence.start, now.tzinfo),
            end=_to_local(occurrence.end, now.tzinfo),
            all_day=not isinstance(occurrence.start, datetime),
        )
        for occurrence in occurrences
    ]
    return sorted(events, key=lambda event: event.start)


def _to_local(moment: date, timezone: tzinfo) -> datetime:
    if isinstance(moment, datetime):
        return moment.astimezone(timezone)
    return datetime.combine(moment, time(), timezone)  # All-day events only have a date.

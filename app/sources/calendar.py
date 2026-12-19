from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class Event:
    title: str
    start: datetime
    end: datetime


async def fetch_events(now: datetime, limit: int = 3) -> list[Event]:
    """The next events, soonest first."""
    today = now.replace(minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    later = today + timedelta(days=3)
    events = [
        Event("Team stand-up", tomorrow.replace(hour=9), tomorrow.replace(hour=9, minute=30)),
        Event("Dentist", tomorrow.replace(hour=14, minute=15), tomorrow.replace(hour=15)),
        Event("Dinner with friends", later.replace(hour=19), later.replace(hour=22)),
    ]
    return events[:limit]

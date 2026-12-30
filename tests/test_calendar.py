import asyncio
from datetime import datetime
from zoneinfo import ZoneInfo

from app.sources import calendar
from app.sources.calendar import fetch_events

NOW = datetime(2026, 3, 27, 12, 0, tzinfo=ZoneInfo("Europe/Amsterdam"))

ICAL = b"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:test
BEGIN:VEVENT
UID:1
SUMMARY:Gym
DTSTART;TZID=Europe/Amsterdam:20260320T180000
DTEND;TZID=Europe/Amsterdam:20260320T190000
RRULE:FREQ=WEEKLY;COUNT=3
END:VEVENT
BEGIN:VEVENT
UID:2
SUMMARY:Trip
DTSTART;VALUE=DATE:20260328
DTEND;VALUE=DATE:20260329
END:VEVENT
END:VCALENDAR
"""


DINNER = b"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:test
BEGIN:VEVENT
UID:3
SUMMARY:Dinner
DTSTART:20260327T190000Z
DTEND:20260327T200000Z
END:VEVENT
END:VCALENDAR
"""


def fetch(monkeypatch, calendars: dict[str, bytes], links: str) -> list | None:
    async def download(url: str) -> bytes | None:
        return calendars.get(url)

    monkeypatch.setattr(calendar, "download", download)
    monkeypatch.setattr(calendar.settings, "calendar_url", links)
    return asyncio.run(fetch_events(NOW, limit=4))


def test_calendars_are_combined_and_sorted(monkeypatch):
    calendars = {"https://a": ICAL, "https://b": DINNER}
    events = fetch(monkeypatch, calendars, "https://a, webcal://b")
    assert [(e.title, e.start.day, e.start.hour, e.all_day) for e in events] == [
        ("Gym", 27, 18, False),
        ("Dinner", 27, 20, False),
        ("Trip", 28, 0, True),
        ("Gym", 3, 18, False),
    ]


def test_a_broken_link_does_not_hide_the_other_calendars(monkeypatch):
    assert len(fetch(monkeypatch, {"https://b": DINNER}, "https://a,https://b")) == 1
    assert fetch(monkeypatch, {}, "https://a,https://b") is None

from datetime import datetime
from zoneinfo import ZoneInfo

from app.sources.calendar import parse_events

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


def test_repeating_and_all_day_events_are_sorted():
    events = parse_events(ICAL, NOW)
    assert [(e.title, e.start.day, e.start.hour, e.all_day) for e in events] == [
        ("Gym", 27, 18, False),
        ("Trip", 28, 0, True),
        ("Gym", 3, 18, False),
    ]

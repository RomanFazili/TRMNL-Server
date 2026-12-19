from zoneinfo import ZoneInfo

from app.sources.metro import parse_departures


def departure(line: str, planned: str, expected: str, status: str = "DRIVING") -> dict:
    return {
        "LinePublicNumber": line,
        "DestinationName50": "Centre",
        "TargetDepartureTime": f"2026-12-19T{planned}",
        "ExpectedDepartureTime": f"2026-12-19T{expected}",
        "TripStopStatus": status,
    }


def test_departures_are_sorted_by_live_time_without_cancelled_trains():
    passes = {
        "1": departure("A", "08:40:00", "08:46:30"),
        "2": departure("B", "08:43:15", "08:43:40"),
        "3": departure("C", "08:42:00", "08:42:00", status="CANCEL"),
    }
    departures = parse_departures(passes, ZoneInfo("Europe/Amsterdam"))
    assert [(d.line, d.delay_minutes) for d in departures] == [("B", 0), ("A", 6)]

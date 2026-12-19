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


def test_only_real_delays_are_shown_and_cancelled_trains_are_hidden():
    passes = {
        "1": departure("A", "08:46:00", "08:49:10"),
        "2": departure("B", "08:43:15", "08:46:10"),
        "3": departure("C", "08:42:00", "08:42:00", status="CANCEL"),
    }
    departures = parse_departures(passes, ZoneInfo("Europe/Amsterdam"))
    assert [(d.line, d.delay_minutes) for d in departures] == [("B", 0), ("A", 3)]

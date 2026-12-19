from zoneinfo import ZoneInfo

from app.sources.sleep import parse_night


def session(start: str, end: str, asleep: str, nap: bool = False) -> dict:
    return {
        "sleep": {
            "interval": {"startTime": start, "endTime": end},
            "type": "STAGES",
            "stages": [{"startTime": start, "endTime": end, "type": "DEEP"}],
            "metadata": {"nap": nap},
            "summary": {"minutesAsleep": asleep},
        }
    }


def test_naps_are_skipped_and_times_are_local():
    data = {
        "dataPoints": [
            session("2026-12-19T14:00:00Z", "2026-12-19T14:30:00Z", "30", nap=True),
            session("2026-12-18T22:15:00Z", "2026-12-19T06:00:00Z", "430"),
        ]
    }
    night = parse_night(data, ZoneInfo("Europe/Amsterdam"))
    assert (f"{night.start:%H:%M}", f"{night.end:%H:%M}") == ("23:15", "07:00")
    assert night.minutes_asleep == 430
    assert [stage.name for stage in night.stages] == ["DEEP"]


def test_no_data():
    assert parse_night({}, ZoneInfo("Europe/Amsterdam")) is None

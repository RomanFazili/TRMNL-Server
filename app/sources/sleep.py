"""Last night's sleep from a Fitbit, through the Google Health API."""

from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from app.config import settings
from app.sources.google import fetch_health


@dataclass
class Stage:
    name: str  # AWAKE, REM, LIGHT or DEEP
    start: datetime
    end: datetime


@dataclass
class Night:
    start: datetime
    end: datetime
    minutes_asleep: int
    stages: list[Stage]  # Empty if the Fitbit could not tell the stages apart.


async def fetch_night() -> Night | None:
    """The most recent night, or None if there is no data."""
    data = await fetch_health("dataTypes/sleep/dataPoints?pageSize=5")
    return parse_night(data, settings.timezone) if data else None


def parse_night(data: dict, timezone: ZoneInfo) -> Night | None:
    def local(time: str) -> datetime:
        return datetime.fromisoformat(time).astimezone(timezone)

    for point in data.get("dataPoints", []):  # Newest first.
        sleep = point["sleep"]
        if sleep.get("metadata", {}).get("nap") or "summary" not in sleep:
            continue
        return Night(
            start=local(sleep["interval"]["startTime"]),
            end=local(sleep["interval"]["endTime"]),
            minutes_asleep=int(sleep["summary"]["minutesAsleep"]),
            stages=[
                Stage(stage["type"], local(stage["startTime"]), local(stage["endTime"]))
                for stage in sleep.get("stages", [])
                if sleep.get("type") == "STAGES"
            ],
        )
    return None

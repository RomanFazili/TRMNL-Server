"""Last night's sleep from a Fitbit, through the Google Health API."""

import json
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from app.config import settings
from app.sources.http import download

TOKEN_URL = "https://oauth2.googleapis.com/token"
SLEEP_URL = "https://health.googleapis.com/v4/users/me/dataTypes/sleep/dataPoints?pageSize=5"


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
    if not settings.google_refresh_token:
        return None
    login = {
        "client_id": settings.google_client_id,
        "client_secret": settings.google_client_secret,
        "refresh_token": settings.google_refresh_token,
        "grant_type": "refresh_token",
    }
    reply = await download(TOKEN_URL, form=login)
    if reply is None:
        return None
    sleep = await download(SLEEP_URL, token=json.loads(reply)["access_token"])
    return parse_night(json.loads(sleep), settings.timezone) if sleep else None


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

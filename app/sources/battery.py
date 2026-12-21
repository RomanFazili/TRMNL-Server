"""Battery levels, with their history in SQLite.

The script in laptop/ sends the AirPods and the laptop. The Fitbit comes from Google.
"""

import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Annotated

from pydantic import BaseModel, Field

from app.config import settings
from app.sources.google import fetch_health

DATABASE = settings.railway_volume_mount_path / "batteries.db"
# One row for each period in which a level stayed the same. Times are Unix timestamps.
TABLE = """CREATE TABLE IF NOT EXISTS levels (
    name TEXT NOT NULL,
    level INTEGER NOT NULL,
    first_seen INTEGER NOT NULL,
    last_seen INTEGER NOT NULL
)"""
LATEST = """SELECT rowid, level, last_seen FROM levels
    WHERE name = ? ORDER BY last_seen DESC, rowid DESC LIMIT 1"""

ESTIMATE_AFTER = timedelta(hours=1)  # Also about how long the case needs to recharge AirPods.
HIDE_AFTER = timedelta(days=3)
DELETE_AFTER = timedelta(days=30)
# Apple promises 4.5 hours of listening, or 24 with the case: 4.3 recharges from a full case.
CASE_PER_RECHARGE = 23

Percentage = Annotated[int, Field(ge=0, le=100)]


class Levels(BaseModel):
    """What the laptop could read just now. None means unknown."""

    left: Percentage | None = None
    right: Percentage | None = None
    case: Percentage | None = None
    laptop: Percentage | None = None


@dataclass
class Battery:
    name: str
    level: int


def save_level(name: str, level: int, seen: datetime) -> None:
    time = int(seen.timestamp())
    with closing(sqlite3.connect(DATABASE)) as database, database:
        database.execute(TABLE)
        row, last_level, _ = database.execute(LATEST, [name]).fetchone() or (None, None, None)
        if level == last_level:
            database.execute("UPDATE levels SET last_seen = ? WHERE rowid = ?", [time, row])
        else:
            database.execute("INSERT INTO levels VALUES (?, ?, ?, ?)", [name, level, time, time])
        oldest = time - int(DELETE_AFTER.total_seconds())
        database.execute("DELETE FROM levels WHERE last_seen < ?", [oldest])


def latest_level(name: str, now: datetime) -> tuple[int, timedelta] | None:
    """The last known level and its age."""
    with closing(sqlite3.connect(DATABASE)) as database, database:
        database.execute(TABLE)
        found = database.execute(LATEST, [name]).fetchone()
    if found is None:
        return None
    age = now - datetime.fromtimestamp(found[2], now.tzinfo)
    return (found[1], age) if age < HIDE_AFTER else None


def estimate_case(case: int, airpods: list[int]) -> int:
    """What is left in a closed case after it has recharged the AirPods, to the nearest 5%."""
    missing = 100 - sum(airpods) / len(airpods) if airpods else 0
    return max(0, 5 * round((case - CASE_PER_RECHARGE * missing / 100) / 5))


async def update_fitbit() -> None:
    data = await fetch_health("pairedDevices") or {}
    for device in data.get("pairedDevices", []):
        if device.get("deviceType") == "TRACKER" and "batteryLevel" in device:
            seen = datetime.fromisoformat(device["lastSyncTime"])
            save_level("fitbit", device["batteryLevel"], seen)


async def fetch_batteries(now: datetime) -> list[Battery]:
    """The batteries on the Home screen, as far as they are known."""
    await update_fitbit()
    batteries = []
    for name in ("case", "fitbit"):
        if latest := latest_level(name, now):
            level, age = latest
            if name == "case" and age > ESTIMATE_AFTER:
                airpods = [latest_level(side, now) for side in ("left", "right")]
                level = estimate_case(level, [known[0] for known in airpods if known])
            batteries.append(Battery(name, level))
    return batteries

"""Live departures from OVapi, which covers all Dutch public transport."""

import json
from dataclasses import dataclass
from datetime import datetime, tzinfo

from app.config import settings
from app.sources.http import download

# OVapi often adds a minute or two to a train and removes it again shortly after.
MIN_DELAY_MINUTES = 3


@dataclass
class Departure:
    line: str
    destination: str
    planned: datetime
    expected: datetime

    @property
    def delay_minutes(self) -> int:
        """The delay, or 0 if it is too small to be trusted."""
        minutes = int((self.expected - self.planned).total_seconds() // 60)
        return minutes if minutes >= MIN_DELAY_MINUTES else 0


async def fetch_departures(now: datetime, limit: int = 5) -> list[Departure] | None:
    """The next departures, soonest first, or None if OVapi cannot be reached."""
    stop = settings.metro_stop_code
    content = await download(f"http://v0.ovapi.nl/tpc/{stop}/departures")
    if content is None:
        return None
    return parse_departures(json.loads(content)[stop]["Passes"], now.tzinfo)[:limit]


def parse_departures(passes: dict[str, dict], timezone: tzinfo) -> list[Departure]:
    departures = [
        Departure(
            line=item["LinePublicNumber"],
            destination=item["DestinationName50"],
            planned=datetime.fromisoformat(item["TargetDepartureTime"]).replace(tzinfo=timezone),
            expected=datetime.fromisoformat(item["ExpectedDepartureTime"]).replace(tzinfo=timezone),
        )
        for item in passes.values()
        if item["TripStopStatus"] not in ("CANCEL", "PASSED")
    ]
    return sorted(departures, key=lambda departure: departure.planned)

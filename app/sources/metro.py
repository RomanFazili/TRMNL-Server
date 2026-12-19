from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class Departure:
    line: str
    destination: str
    planned: datetime
    delay_minutes: int = 0

    @property
    def expected(self) -> datetime:
        return self.planned + timedelta(minutes=self.delay_minutes)


async def fetch_departures(now: datetime, limit: int = 5) -> list[Departure]:
    """The next departures from one station, soonest first."""
    delays = [0, 2, 0, 0, 4]
    departures = [
        Departure("52", "Noord", now + timedelta(minutes=3 + 6 * i), delay)
        for i, delay in enumerate(delays)
    ]
    return departures[:limit]

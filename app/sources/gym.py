from dataclasses import dataclass

BUSYNESS = [12, 34, 58, 62, 45, 38, 35, 40, 42, 38, 44, 63, 88, 95, 82, 56, 30, 14]


@dataclass
class HourlyBusyness:
    hour: int
    percent: int


async def fetch_busyness() -> list[HourlyBusyness]:
    """Typical busyness for each opening hour."""
    return [HourlyBusyness(hour, percent) for hour, percent in enumerate(BUSYNESS, start=6)]

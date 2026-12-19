"""Decides which screen to show and how long the device sleeps afterwards."""

from dataclasses import dataclass
from datetime import datetime, time, timedelta
from enum import StrEnum

PAGE_DURATION = timedelta(minutes=10)  # How long other screens stay before Home returns.
METRO_INTERVAL = timedelta(minutes=2)
METRO_UPDATES = PAGE_DURATION // METRO_INTERVAL - 1


class Screen(StrEnum):
    """All screens, in the order the button goes through them."""

    HOME = "home"
    METRO = "metro"
    GYM = "gym"
    SLEEP = "sleep"


@dataclass
class Navigator:
    """Tracks what the device is showing.

    A click moves one screen ahead and a double-click moves two. A timer wake returns to
    Home, except that Metro first updates itself a few times.
    """

    home_interval: timedelta
    night_start: time
    wake_time: time
    screen: Screen = Screen.HOME
    metro_updates_left: int = 0

    def advance(self, steps: int) -> Screen:
        """Move ahead by a number of screens, or pass 0 for a timer wake."""
        if steps:
            screens = list(Screen)
            self.screen = screens[(screens.index(self.screen) + steps) % len(screens)]
            self.metro_updates_left = METRO_UPDATES
        elif self.screen is Screen.METRO and self.metro_updates_left > 0:
            self.metro_updates_left -= 1
        else:
            self.screen = Screen.HOME
        return self.screen

    def sleep_seconds(self, now: datetime) -> int:
        match self.screen:
            case Screen.HOME:
                return self._home_sleep_seconds(now)
            case Screen.METRO:
                return int(METRO_INTERVAL.total_seconds())
            case _:
                return int(PAGE_DURATION.total_seconds())

    def _home_sleep_seconds(self, now: datetime) -> int:
        wake = now.replace(hour=self.wake_time.hour, minute=self.wake_time.minute, second=0)
        if wake <= now:
            wake += timedelta(days=1)
        # Timestamps rather than datetimes, so clock changes are counted correctly.
        until_wake = int(wake.timestamp() - now.timestamp())

        is_night = now.time() >= self.night_start or now.time() < self.wake_time
        if is_night:
            return max(until_wake, 60)
        return min(int(self.home_interval.total_seconds()), until_wake)

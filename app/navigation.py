"""Decides which screen to show and how long the device sleeps afterwards."""

from dataclasses import dataclass
from datetime import datetime, time, timedelta
from enum import StrEnum

HOME_INTERVAL = timedelta(hours=2)
METRO_INTERVAL = timedelta(minutes=1)
METRO_UPDATES = 5
GYM_DURATION = timedelta(minutes=10)


class Screen(StrEnum):
    HOME = "home"
    METRO = "metro"
    GYM = "gym"


NEXT_SCREEN = {
    Screen.HOME: Screen.METRO,
    Screen.METRO: Screen.GYM,
    Screen.GYM: Screen.HOME,
}


@dataclass
class Navigator:
    """Tracks what the device is showing.

    A button press moves to the next screen. A timer wake returns to Home, except that
    Metro first updates itself a few times.
    """

    night_start: time
    wake_time: time
    screen: Screen = Screen.HOME
    metro_updates_left: int = 0

    def advance(self, pressed: bool) -> Screen:
        if pressed:
            self.screen = NEXT_SCREEN[self.screen]
            self.metro_updates_left = METRO_UPDATES
        elif self.screen is Screen.METRO and self.metro_updates_left > 0:
            self.metro_updates_left -= 1
        else:
            self.screen = Screen.HOME
        return self.screen

    def sleep_seconds(self, now: datetime) -> int:
        match self.screen:
            case Screen.METRO:
                return int(METRO_INTERVAL.total_seconds())
            case Screen.GYM:
                return int(GYM_DURATION.total_seconds())
            case Screen.HOME:
                return self._home_sleep_seconds(now)

    def _home_sleep_seconds(self, now: datetime) -> int:
        wake = now.replace(hour=self.wake_time.hour, minute=self.wake_time.minute, second=0)
        if wake <= now:
            wake += timedelta(days=1)
        # Timestamps rather than datetimes, so clock changes are counted correctly.
        until_wake = int(wake.timestamp() - now.timestamp())

        is_night = now.time() >= self.night_start or now.time() < self.wake_time
        if is_night:
            return max(until_wake, 60)
        return min(int(HOME_INTERVAL.total_seconds()), until_wake)

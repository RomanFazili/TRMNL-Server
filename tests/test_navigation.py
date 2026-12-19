from datetime import datetime, time
from zoneinfo import ZoneInfo

import pytest

from app.navigation import METRO_UPDATES, Navigator, Screen

TZ = ZoneInfo("Europe/Amsterdam")


@pytest.fixture
def navigator() -> Navigator:
    return Navigator(night_start=time(23, 0), wake_time=time(6, 45))


def test_presses_cycle_through_screens(navigator):
    screens = [navigator.advance(pressed=True) for _ in range(3)]
    assert screens == [Screen.METRO, Screen.GYM, Screen.HOME]


def test_metro_updates_itself_then_returns_home(navigator):
    navigator.advance(pressed=True)
    updates = [navigator.advance(pressed=False) for _ in range(METRO_UPDATES)]
    assert updates == [Screen.METRO] * METRO_UPDATES
    assert navigator.advance(pressed=False) is Screen.HOME


def test_gym_returns_home_on_timer(navigator):
    navigator.advance(pressed=True)
    navigator.advance(pressed=True)
    assert navigator.advance(pressed=False) is Screen.HOME


@pytest.mark.parametrize(
    ("now", "expected_minutes"),
    [
        (datetime(2026, 1, 5, 12, 0, tzinfo=TZ), 120),
        (datetime(2026, 1, 5, 23, 0, tzinfo=TZ), 7 * 60 + 45),
        (datetime(2026, 1, 5, 5, 45, tzinfo=TZ), 60),
        (datetime(2026, 3, 28, 23, 45, tzinfo=TZ), 6 * 60),  # Clocks go forward this night.
    ],
)
def test_home_sleep_time(navigator, now, expected_minutes):
    assert navigator.sleep_seconds(now) == expected_minutes * 60

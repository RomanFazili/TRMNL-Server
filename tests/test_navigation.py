from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

import pytest

from app.navigation import Navigator, Screen

TZ = ZoneInfo("Europe/Amsterdam")


@pytest.fixture
def navigator() -> Navigator:
    return Navigator(timedelta(minutes=30), night_start=time(23, 0), wake_time=time(6, 45))


def test_clicks_cycle_through_screens(navigator):
    screens = [navigator.advance(1) for _ in range(4)]
    assert screens == [Screen.METRO, Screen.GYM, Screen.SLEEP, Screen.HOME]


def test_double_clicks_skip_a_screen(navigator):
    assert [navigator.advance(2) for _ in range(2)] == [Screen.GYM, Screen.HOME]


@pytest.mark.parametrize("clicks", [1, 2, 3])
def test_every_screen_returns_home_after_ten_minutes(navigator, clicks):
    for _ in range(clicks):
        navigator.advance(1)
    seconds = 0
    while navigator.screen is not Screen.HOME:
        seconds += navigator.sleep_seconds(datetime(2026, 1, 5, 12, 0, tzinfo=TZ))
        navigator.advance(0)
    assert seconds == 10 * 60


@pytest.mark.parametrize(
    ("now", "expected_minutes"),
    [
        (datetime(2026, 1, 5, 12, 0, tzinfo=TZ), 30),
        (datetime(2026, 1, 5, 23, 0, tzinfo=TZ), 7 * 60 + 45),
        (datetime(2026, 1, 5, 5, 45, tzinfo=TZ), 60),
        (datetime(2026, 3, 28, 23, 45, tzinfo=TZ), 6 * 60),  # Clocks go forward this night.
    ],
)
def test_home_sleep_time(navigator, now, expected_minutes):
    assert navigator.sleep_seconds(now) == expected_minutes * 60

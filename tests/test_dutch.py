from datetime import date

from app.dutch import DUTCH, dutch
from app.icons import CONDITIONS
from app.pages import day_label


def test_dates_and_phrases():
    assert dutch("Sunday 20 December") == "Zondag 20 december"
    assert dutch("Partly cloudy") == "Half bewolkt"


def test_calendar_days():
    today = date(2026, 12, 20)
    labels = [day_label(date(2026, 12, day), today) for day in (20, 21, 22)]
    assert labels == ["Vandaag", "Morgen", "Dinsdag 22 december"]


def test_every_weather_condition_is_translated():
    assert all(name in DUTCH for _, name, _ in CONDITIONS)

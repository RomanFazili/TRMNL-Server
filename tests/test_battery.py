import asyncio
import io
import sqlite3
from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import main
from app.pixels import COLOURS, DRAWINGS
from app.sources import battery
from app.sources.battery import estimate_case, fetch_batteries, save_level

NOW = datetime.now().astimezone()
TOKEN = {"Access-Token": "test-token"}


@pytest.fixture(autouse=True)
def database(monkeypatch, tmp_path):
    monkeypatch.setattr(battery, "DATABASE", tmp_path / "batteries.db")
    return tmp_path / "batteries.db"


def shown() -> list[tuple]:
    batteries = asyncio.run(fetch_batteries(NOW))
    return [(item.name, item.level) for item in batteries]


def test_history_has_one_row_per_change(database):
    for minutes, level in enumerate((60, 60, 50, 60)):
        save_level("case", level, NOW + timedelta(minutes=minutes))
    rows = sqlite3.connect(database).execute("SELECT level, last_seen - first_seen FROM levels")
    assert rows.fetchall() == [(60, 60), (50, 0), (60, 0)]


def test_old_history_is_deleted(database):
    save_level("case", 60, NOW - timedelta(days=31))
    save_level("fitbit", 71, NOW)
    rows = sqlite3.connect(database).execute("SELECT name FROM levels")
    assert rows.fetchall() == [("fitbit",)]


def test_case_is_estimated_after_a_night():
    evening = NOW - timedelta(hours=8)
    for name, level in (("left", 40), ("right", 40), ("case", 60)):
        save_level(name, level, evening)
    assert shown() == [("case", 45)]
    save_level("case", 50, NOW)
    assert shown() == [("case", 50)]


def test_estimates_stay_in_range():
    assert estimate_case(60, []) == 60
    assert estimate_case(10, [0, 0]) == 0


def test_fitbit_battery_is_read(monkeypatch):
    async def fetch_health(_: str) -> dict:
        tracker = {"deviceType": "TRACKER", "batteryLevel": 71, "lastSyncTime": NOW.isoformat()}
        return {"pairedDevices": [{"deviceType": "SCALE", "batteryLevel": 5}, tracker]}

    monkeypatch.setattr(battery, "fetch_health", fetch_health)
    assert shown() == [("fitbit", 71)]


def test_only_the_owner_can_send_levels():
    client = TestClient(main.app)
    assert client.post("/api/battery", json={"case": 60}).status_code == 401
    assert client.post("/api/battery", json={"case": 160}, headers=TOKEN).status_code == 422
    assert client.post("/api/battery", json={"case": 60}, headers=TOKEN).status_code == 204
    assert shown() == [("case", 60)]


@pytest.mark.parametrize("name", DRAWINGS)
def test_drawings_are_rectangular(name):
    assert len({len(row) for row in DRAWINGS[name].split()}) == 1


def is_drawn(picture: Image.Image, name: str, scale: int) -> bool:
    """Whether every pixel of a drawing is exactly one block of screen pixels."""
    greys = {"#": 0, "+": 170, "o": 255}
    pixels = picture.load()
    expected = [
        (x * scale + dx, y * scale + dy, greys[pixel])
        for y, row in enumerate(DRAWINGS[name].split())
        for x, pixel in enumerate(row)
        if pixel in COLOURS
        for dx in range(scale)
        for dy in range(scale)
    ]
    return any(
        all(pixels[left + x, top + y] == grey for x, y, grey in expected)
        for left in range(300, 700)
        for top in range(425, 450)
    )


def test_pixel_art_is_sharp_on_the_display():
    save_level("case", 60, NOW)
    save_level("fitbit", 71, NOW)
    with TestClient(main.app) as client:
        reply = client.get("/api/display", headers=TOKEN).json()
        picture = Image.open(io.BytesIO(client.get(reply["image_url"]).content)).convert("L")
    assert is_drawn(picture, "case", 2)
    assert is_drawn(picture, "fitbit", 2)

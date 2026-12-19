import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app import main
from app.navigation import Navigator

TOKEN = {"Access-Token": "test-token"}


@pytest.fixture(scope="module")
def browser_client():
    with TestClient(main.app) as client:
        yield client


@pytest.fixture
def client(browser_client, monkeypatch):
    navigator = Navigator(main.settings.night_start, main.settings.wake_time)
    monkeypatch.setattr(main, "navigator", navigator)
    return browser_client


def wake(client, source: str) -> dict:
    response = client.get("/api/display", headers={**TOKEN, "Update-Source": source})
    assert response.status_code == 200
    return response.json()


def test_button_and_timer_choose_the_screen(client):
    names = [wake(client, source)["filename"] for source in ("timer", "button", "button", "timer")]
    assert [name.split("-")[0] for name in names] == ["home", "metro", "gym", "home"]


@pytest.mark.parametrize("presses", [0, 1, 2])
def test_images_fit_the_device(client, presses):
    reply = wake(client, "timer")
    for _ in range(presses):
        reply = wake(client, "button")
    assert len(reply["filename"]) <= 31

    image = client.get(reply["image_url"])
    assert image.headers["content-type"] == "image/png"
    assert len(image.content) < 90_000
    picture = Image.open(io.BytesIO(image.content))
    assert picture.size == (800, 480)
    assert 2 <= len(picture.getcolors()) <= 4


def test_unknown_devices_are_refused(client):
    assert client.get("/api/display").status_code == 401
    assert client.get("/api/display", headers={"Access-Token": "wrong"}).status_code == 401
    assert client.get("/api/setup", headers={"ID": "00:00:00:00:00:00"}).status_code == 404
    assert client.get("/images/home.png").status_code == 404
    assert client.get("/preview/home").status_code == 404


def test_setup_gives_the_token_to_the_configured_device(client):
    reply = client.get("/api/setup", headers={"ID": "aa:bb:cc:dd:ee:ff"}).json()
    assert reply["api_key"] == "test-token"

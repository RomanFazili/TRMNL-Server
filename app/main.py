"""The three endpoints a TRMNL device talks to, plus the images it downloads."""

import hashlib
import hmac
import logging
import secrets
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response
from fastapi.responses import HTMLResponse

from app.config import Settings
from app.navigation import Navigator, Screen
from app.pages import build_document, build_page
from app.render import Renderer

logger = logging.getLogger("uvicorn.error")
settings = Settings()
navigator = Navigator(settings.night_start, settings.wake_time)
renderer = Renderer()
images: dict[Screen, tuple[str, bytes]] = {}


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    await renderer.start()
    yield
    await renderer.stop()


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


def require_device(access_token: Annotated[str, Header()] = "") -> None:
    if not secrets.compare_digest(access_token.encode(), settings.device_token.encode()):
        raise HTTPException(401, "Unknown device token")


def image_name(screen: Screen, now: datetime) -> str:
    """Name in the format the firmware expects: 13 fixed characters, then the time.

    The fixed part contains a hash of the secret token, so image URLs cannot be guessed.
    """
    digest = hmac.new(settings.device_token.encode(), screen.encode(), hashlib.sha256).hexdigest()
    return f"{f'{screen}-{digest}'[:13]}-{int(now.timestamp())}"


async def update_image(screen: Screen, now: datetime) -> str:
    """Render a screen. An unchanged image keeps its name, so the device skips the download."""
    page = await build_page(screen, now)
    png = await renderer.render(page, one_bit=screen is Screen.METRO)
    if screen not in images or images[screen][1] != png:
        images[screen] = (image_name(screen, now), png)
    return images[screen][0]


@app.get("/api/setup")
async def setup(id: Annotated[str, Header()] = "") -> dict:
    """Called once, after Wi-Fi setup, to exchange the MAC address for a token."""
    if id.upper() != settings.device_id.upper():
        raise HTTPException(404, "Unknown device")
    return {
        "status": 200,
        "api_key": settings.device_token,
        "friendly_id": "TRMNL",
        "image_url": "",
        "message": "Connected to your own server",
    }


@app.get("/api/display", dependencies=[Depends(require_device)])
async def display(update_source: Annotated[str, Header()] = "") -> dict:
    """Called on every wake. The Update-Source header tells a press from a timer."""
    now = datetime.now(settings.timezone)
    screen = navigator.advance(pressed=update_source == "button")
    filename = await update_image(screen, now)
    sleep = navigator.sleep_seconds(now)
    logger.info("wake=%s screen=%s sleep=%ds", update_source or "unknown", screen, sleep)
    return {
        "status": 0,
        "image_url": f"{settings.base_url}/images/{filename}.png",
        "filename": filename,
        "refresh_rate": sleep,
        "reset_firmware": False,
        "update_firmware": False,
        "firmware_url": None,
        "special_function": "none",
    }


@app.get("/images/{filename}.png")
async def image(filename: str) -> Response:
    for name, png in images.values():
        if name == filename:
            return Response(png, media_type="image/png")
    raise HTTPException(404)


@app.post("/api/log", dependencies=[Depends(require_device)], status_code=204)
async def log(request: Request) -> None:
    """Errors reported by the device."""
    logger.warning("device log: %s", (await request.body())[:2000].decode(errors="replace"))


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


if settings.preview:

    @app.get("/preview/{screen}")
    async def preview(screen: Screen) -> HTMLResponse:
        """A screen as a normal web page, for designing in the browser."""
        now = datetime.now(settings.timezone)
        return HTMLResponse(build_document(await build_page(screen, now)))

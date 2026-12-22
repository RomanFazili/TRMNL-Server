"""The endpoints for the TRMNL device and for the battery levels from the laptop."""

import hashlib
import hmac
import logging
import secrets
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response
from fastapi.responses import HTMLResponse

from app.config import settings
from app.navigation import Navigator, Screen
from app.pages import build_document, build_page
from app.render import Renderer
from app.sources.battery import Levels, save_level

logger = logging.getLogger("uvicorn.error")
navigator = Navigator(
    timedelta(minutes=settings.home_refresh_minutes), settings.night_start, settings.wake_time
)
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
    if not settings.device_id or id.upper() != settings.device_id.upper():
        raise HTTPException(404, "Unknown device")
    return {
        "status": 200,
        "api_key": settings.device_token,
        "friendly_id": "TRMNL",
        "image_url": "",
        "message": "Connected to your own server",
    }


@app.get("/api/display", dependencies=[Depends(require_device)])
async def display(
    update_source: Annotated[str, Header()] = "",
    special_function: Annotated[str, Header(convert_underscores=False)] = "",
) -> dict:
    """Called on every wake. The headers tell a click, a double-click and a timer apart."""
    now = datetime.now(settings.timezone)
    clicks = 2 if special_function else int(update_source == "button")
    screen = navigator.advance(clicks)
    filename = await update_image(screen, now)
    sleep = navigator.sleep_seconds(now)
    logger.info("clicks=%d screen=%s sleep=%ds", clicks, screen, sleep)
    return {
        "status": 0,
        "image_url": f"{settings.base_url}/images/{filename}.png",
        "filename": filename,
        "refresh_rate": sleep,
        "reset_firmware": False,
        "update_firmware": False,
        "firmware_url": None,
        # Makes a double-click ask for an image too, and lets us choose which one.
        "special_function": "guest_mode",
        "action": "guest_mode",
    }


@app.get("/images/{filename}.png")
async def image(filename: str) -> Response:
    for name, png in images.values():
        if name == filename:
            return Response(png, media_type="image/png")
    raise HTTPException(404)


@app.post("/api/battery", dependencies=[Depends(require_device)], status_code=204)
async def battery(levels: Levels) -> None:
    """Battery levels from the script in laptop/. They are kept as a history."""
    now = datetime.now(settings.timezone)
    for name, level in levels.model_dump(exclude_none=True).items():
        save_level(name, level, now)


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

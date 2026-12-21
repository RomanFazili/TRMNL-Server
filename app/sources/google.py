"""Reads Fitbit data through the Google Health API."""

import json

from app.config import settings
from app.sources.http import download

TOKEN_URL = "https://oauth2.googleapis.com/token"
HEALTH_URL = "https://health.googleapis.com/v4/users/me"


async def fetch_health(path: str) -> dict | None:
    """The reply for a path, or None if Fitbit isn't connected or cannot be reached."""
    if not settings.google_refresh_token:
        return None
    login = {
        "client_id": settings.google_client_id,
        "client_secret": settings.google_client_secret,
        "refresh_token": settings.google_refresh_token,
        "grant_type": "refresh_token",
    }
    reply = await download(TOKEN_URL, form=login)
    if reply is None:
        return None
    content = await download(f"{HEALTH_URL}/{path}", token=json.loads(reply)["access_token"])
    return json.loads(content) if content else None

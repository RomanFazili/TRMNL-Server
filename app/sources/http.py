import logging

import httpx

logger = logging.getLogger("uvicorn.error")


async def download(url: str) -> bytes | None:
    """The content of a URL, or None if it cannot be reached."""
    headers = {"User-Agent": "trmnl-server"}
    try:
        async with httpx.AsyncClient(timeout=5, follow_redirects=True, headers=headers) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.content
    except httpx.HTTPError as error:
        # Log only the type, because the message contains the URL, which can be private.
        logger.warning("download failed: %s", type(error).__name__)
        return None

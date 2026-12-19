"""Turns HTML into PNG files the TRMNL OG can draw."""

import asyncio
import io

from PIL import Image
from playwright.async_api import Browser, Page, Playwright, async_playwright

from app.pages import build_document

WIDTH, HEIGHT = 800, 480

# terminalize() is TRMNL Framework's layout pass. It must run after every content change.
SHOW_SCREEN = """async (html) => {
    document.body.innerHTML = html;
    await terminalize();
    await document.fonts.ready;
}"""


def to_png(screenshot: bytes, one_bit: bool = False) -> bytes:
    """Reduce a screenshot to the four greys of the display, or to pure black and white.

    The device redraws 1-bit images with less flicker, which suits frequent updates.
    """
    grey = Image.open(io.BytesIO(screenshot)).convert("L")
    output = io.BytesIO()
    if one_bit:
        grey.convert("1", dither=Image.Dither.NONE).save(output, "PNG", optimize=True)
    else:
        levels = grey.point(lambda value: round(value / 85))
        levels.putpalette([level * 85 for level in range(4) for _ in "rgb"])
        levels.save(output, "PNG", bits=2, optimize=True)
    return output.getvalue()


class Renderer:
    """Keeps one browser page open, because loading the 19 MB framework CSS is slow."""

    _playwright: Playwright
    _browser: Browser
    _page: Page

    def __init__(self) -> None:
        self._lock = asyncio.Lock()

    async def start(self) -> None:
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch()
        self._page = await self._browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
        await self._page.set_content(build_document(), wait_until="load", timeout=60_000)

    async def stop(self) -> None:
        await self._browser.close()
        await self._playwright.stop()

    async def render(self, html: str, one_bit: bool = False) -> bytes:
        async with self._lock:
            await self._page.evaluate(SHOW_SCREEN, html)
            screenshot = await self._page.screenshot()
        return await asyncio.to_thread(to_png, screenshot, one_bit)

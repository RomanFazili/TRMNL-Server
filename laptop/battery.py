"""Send the battery levels of this laptop and nearby AirPods to the server when they change.

The AirPods format isn't documented by Apple; it was worked out by projects such as OpenPods.
"""

import asyncio
import contextlib
from datetime import datetime
from pathlib import Path

import httpx
import psutil
from bleak import BleakScanner
from bleak.backends.device import BLEDevice
from bleak.backends.scanner import AdvertisementData
from bleak.exc import BleakError
from pydantic_settings import BaseSettings, SettingsConfigDict

CHECK_SECONDS = 2
RESTART_SECONDS = 50  # Sends unchanged levels within a minute, and recovers after sleep.
RETRY_SECONDS = 30
MIN_SIGNAL = -80  # Ignore AirPods that are far away.
APPLE = 0x004C
AIRPODS_MESSAGE = b"\x07\x19\x01"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=Path(__file__).with_name(".env"), extra="ignore")

    server_url: str
    device_token: str
    airpods_model: str = ""


def parse_airpods(data: bytes) -> dict[str, int]:
    """Levels are sent in steps of 10%. Higher numbers than 10 mean unknown."""
    first, second = data[6] >> 4, data[6] & 0x0F
    left, right = (second, first) if data[5] & 0x20 else (first, second)
    levels = {"left": left, "right": right, "case": data[7] & 0x0F}
    return {name: level * 10 for name, level in levels.items() if level <= 10}


async def send(settings: Settings, levels: dict[str, int]) -> None:
    async with httpx.AsyncClient(base_url=settings.server_url) as client:
        headers = {"Access-Token": settings.device_token}
        response = await client.post("/api/battery", json=levels, headers=headers)
        response.raise_for_status()
    print(f"{datetime.now():%H:%M:%S}  sent {levels}", flush=True)


async def watch(settings: Settings, heard: dict[str, int]) -> None:
    """Send the levels once, and after that every change, until it is time to start again."""
    airpods = AIRPODS_MESSAGE + bytes.fromhex(settings.airpods_model)

    def listen(_: BLEDevice, advertisement: AdvertisementData) -> None:
        data = advertisement.manufacturer_data.get(APPLE, b"")
        if data.startswith(airpods) and len(data) >= 8 and advertisement.rssi >= MIN_SIGNAL:
            heard.update(parse_airpods(data))

    sent = {}
    async with BleakScanner(listen):
        for _ in range(RESTART_SECONDS // CHECK_SECONDS):
            await asyncio.sleep(CHECK_SECONDS)
            if battery := psutil.sensors_battery():
                heard["laptop"] = round(battery.percent)
            levels = dict(heard)
            if levels.items() - sent.items():
                await send(settings, levels)
                sent |= levels
            heard.clear()


async def main() -> None:
    settings = Settings()
    heard = {}  # Kept when sending fails, so the last level before the case closes isn't lost.
    while True:
        try:
            await watch(settings, heard)
        except (httpx.HTTPError, BleakError, OSError) as error:
            print(f"Trying again in {RETRY_SECONDS} seconds: {error!r}", flush=True)
            await asyncio.sleep(RETRY_SECONDS)


if __name__ == "__main__":
    with contextlib.suppress(KeyboardInterrupt):
        asyncio.run(main())

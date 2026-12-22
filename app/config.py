from datetime import time
from pathlib import Path
from zoneinfo import ZoneInfo

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration from environment variables or a local .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    base_url: str
    device_token: str
    calendar_url: str
    metro_stop_code: str
    device_id: str = ""  # Empty means that no device can register.
    latitude: float = 52.37
    longitude: float = 4.89
    timezone: ZoneInfo = ZoneInfo("Europe/Amsterdam")
    home_refresh_minutes: int = 30
    night_start: time = time(23, 0)
    wake_time: time = time(6, 45)
    google_client_id: str = ""
    google_client_secret: str = ""
    google_refresh_token: str = ""
    railway_volume_mount_path: Path = Path()  # Set by Railway if the service has a volume.
    preview: bool = False


settings = Settings()

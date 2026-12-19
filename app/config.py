from datetime import time
from zoneinfo import ZoneInfo

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration from environment variables or a local .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    base_url: str
    device_token: str
    device_id: str
    calendar_url: str
    metro_stop_code: str
    timezone: ZoneInfo = ZoneInfo("Europe/Amsterdam")
    night_start: time = time(23, 0)
    wake_time: time = time(6, 45)
    preview: bool = False


settings = Settings()

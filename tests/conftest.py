import os
import tempfile

os.environ.update(
    BASE_URL="http://test",
    DEVICE_TOKEN="test-token",
    DEVICE_ID="AA:BB:CC:DD:EE:FF",
    TIMEZONE="Europe/Amsterdam",
    NIGHT_START="23:00",
    WAKE_TIME="06:45",
    LATITUDE="52.37",
    LONGITUDE="4.89",
    HOME_REFRESH_MINUTES="30",
    GOOGLE_REFRESH_TOKEN="",
    PREVIEW="false",
    RAILWAY_VOLUME_MOUNT_PATH=tempfile.mkdtemp(),
    METRO_STOP_CODE="0",
    CALENDAR_URL="http://127.0.0.1:9/calendar.ics",
)

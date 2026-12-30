# trmnl-server

A small async server for the [TRMNL OG](https://trmnl.com) e-paper display. It replaces TRMNL's
hosted service, so that the button and the timer can show different screens. This is a personal
project, not an official TRMNL one.

| Home | Metro |
|---|---|
| ![Home](docs/home.png) | ![Metro](docs/metro.png) |

| Gym | Sleep |
|---|---|
| ![Gym](docs/gym.png) | ![Sleep](docs/sleep.png) |

| Part | Source | Needed |
|---|---|---|
| Calendar | One or more iCal links, such as iCloud calendars | Yes |
| Metro | [OVapi](https://github.com/skywave/KV78Turbo-OVAPI/wiki), Dutch public transport only | Yes |
| Weather | [Open-Meteo](https://open-meteo.com) (CC BY 4.0, free for non-commercial use) | No key needed |
| Sleep, Fitbit battery | Google Health API | Optional |
| AirPods battery | A script on a Windows laptop | Optional |
| Gym | **Made-up example data**, in `app/sources/gym.py` | - |

The text on Home is Dutch. Change the words in `app/dutch.py` for another language.

## How it works

The device calls `/api/display` on every wake, and its headers say why it woke. The server answers
with an image and the number of seconds to sleep.

- **Home** is the default. It updates every `HOME_REFRESH_MINUTES`, but not at night.
- **A click** goes to the next screen: Home, Metro, Gym, Sleep, and back to Home.
- **A double-click** skips one screen, so from Home it goes to Gym.
- **10 minutes after the last click**, Home returns. Until then, Metro updates every 2 minutes.

Screens are Jinja2 templates styled with
[TRMNL Framework](https://github.com/usetrmnl/trmnl-framework). A headless browser that stays open
turns them into PNG files.

```text
app/main.py         endpoints for the device
app/navigation.py   which screen to show, and for how long
app/pages.py        data + template = HTML
app/charts.py       SVG charts
app/icons.py        weather icons
app/pixels.py       pixel art for the battery levels
app/dutch.py        Dutch words for the Home screen
app/render.py       HTML to PNG
app/sources/        weather, calendar, metro, gym, sleep, battery, and the Google login
laptop/battery.py   sends battery levels from a laptop
```

## Run locally

Requires Python 3.11 or newer. On Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
playwright install --only-shell chromium
copy .env.example .env
uvicorn app.main:app
```

Set `PREVIEW=true` in `.env` to design screens at <http://localhost:8000/preview/home>. Template
changes show up when you refresh the page. Do not use `--reload` on Windows, because it can stop
the browser from starting.

```powershell
pytest
ruff check .
```

## Deploy on Railway

1. Create a project from this GitHub repository. Railway builds the `Dockerfile`.
2. Set the variables from `.env.example`. `BASE_URL` is the public address Railway gives you.
3. Keep it at one replica, with app sleeping turned off.
4. To keep the battery history after a deploy, add a volume with mount path `/data` and set
   `RAILWAY_RUN_UID=0`, because the volume belongs to root.

## Connect the device

1. Update the device to the latest firmware through TRMNL first.
2. Set `DEVICE_ID` to the MAC address of the device.
3. Hold the button for about 6 seconds to open the Wi-Fi setup.
4. Enter `BASE_URL` as the custom server.
5. Once it works, clear `DEVICE_ID`, so that nobody else can register. Set it again before you reset
   the device or change the server address.

To go back, repeat these steps with TRMNL's own server address.

## Connect your Fitbit

1. Create a **Web application** client on Google's
   [Personal mode page](https://console.cloud.google.com/auth/overview/personal), with
   `https://developers.google.com/oauthplayground` as redirect URI.
2. Enable the
   [Google Health API](https://console.cloud.google.com/apis/library/health.googleapis.com) in that
   project.
3. In the [OAuth Playground](https://developers.google.com/oauthplayground), open the settings and
   enter your own client ID and secret. Authorize
   `https://www.googleapis.com/auth/googlehealth.sleep.readonly` and
   `https://www.googleapis.com/auth/googlehealth.settings.readonly` (for the battery) together, and
   exchange the code for tokens.
4. Set `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` and `GOOGLE_REFRESH_TOKEN`.

## Show battery levels

The bottom bar shows the AirPods case and the Fitbit. Levels are kept in SQLite for 30 days.

**AirPods.** `laptop/battery.py` runs on a Windows laptop and listens over Bluetooth. It sends every
change at once, and otherwise every minute. AirPods are silent in a closed case. After an hour of
silence Home shows an estimate: the last level of the case, minus what it needed to recharge the
AirPods.

```powershell
cd laptop
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
copy .env.example .env
```

Fill in `laptop/.env` and test it with `.venv\Scripts\python battery.py`. This keeps it running in the
background, also after a restart:

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1
```

**Fitbit.** Uses the same connection as Sleep, above. The level is from its last sync with your phone.

## License

[MIT](LICENSE)

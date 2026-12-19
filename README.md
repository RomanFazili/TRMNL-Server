# trmnl-server

A small async server for the [TRMNL OG](https://trmnl.com) e-paper display. It replaces TRMNL's
hosted service, so that the button and the timer can show different screens.

| Home | Metro | Gym |
|---|---|---|
| ![Home](docs/home.png) | ![Metro](docs/metro.png) | ![Gym](docs/gym.png) |

The calendar reads an iCal link from `CALENDAR_URL`. Metro shows live
departures from [OVapi](https://github.com/skywave/KV78Turbo-OVAPI/wiki) for the platform in
`METRO_STOP_CODE`. Weather and gym still return dummy data. Replace it per source in `app/sources/`.

## How it works

The device calls `/api/display` on every wake, and its `Update-Source` header says why it woke.
The server answers with an image and the number of seconds to sleep.

| Wake | Screen | Sleeps for |
|---|---|---|
| Timer | Home | 2 hours, or until `WAKE_TIME` at night |
| Button | Metro | 1 minute, 5 times, then Home |
| Button again | Gym | 10 minutes, then Home |
| Button again | Home | As above |

Screens are Jinja2 templates styled with
[TRMNL Framework](https://github.com/usetrmnl/trmnl-framework). A headless browser that stays open
turns them into PNG files.

```text
app/main.py         endpoints for the device
app/navigation.py   which screen to show, and for how long
app/pages.py        data + template = HTML
app/charts.py       SVG charts
app/render.py       HTML to PNG
app/sources/        weather, calendar, metro, gym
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

## Connect the device

1. Update the device to the latest firmware through TRMNL first.
2. Hold the button for about 6 seconds to open the Wi-Fi setup.
3. Enter `BASE_URL` as the custom server.

To go back, repeat these steps with TRMNL's own server address.

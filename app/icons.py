"""Weather icons, drawn in black and white so they stay sharp on e-paper."""

from markupsafe import Markup

SUN = (
    '<circle cx="32" cy="32" r="12"/><path d="M32 8v6M32 50v6M8 32h6M50 32h6'
    'M15 15l4 4M45 45l4 4M15 49l4-4M45 19l4-4"/>'
)
MOON = '<path d="M36 10a22 22 0 1 0 18 32a18 18 0 0 1-18-32z"/>'
CLOUD = '<path d="M18 48a11 11 0 0 1 1-22a15 15 0 0 1 28-3a12 12 0 0 1 1 25z"/>'
SMALL_SKY = '<g transform="translate(20 -4) scale(.7)">{}</g>'
RAISED_CLOUD = f'<g transform="translate(0 -6)">{CLOUD}</g>'

# The last WMO weather code each description applies to, in ascending order.
CONDITIONS = (
    (1, "Clear", "{sky}"),
    (2, "Partly cloudy", f"{SMALL_SKY.format('{sky}')}{CLOUD}"),
    (3, "Cloudy", CLOUD),
    (48, "Fog", f'{RAISED_CLOUD}<path d="M12 51h40M18 59h28"/>'),
    (57, "Drizzle", f'{RAISED_CLOUD}<path d="M24 51l-2 5M42 51l-2 5"/>'),
    (67, "Rain", f'{RAISED_CLOUD}<path d="M22 50l-3 9M34 50l-3 9M46 50l-3 9"/>'),
    (77, "Snow", f'{RAISED_CLOUD}<path d="M20 52v0M32 52v0M44 52v0M26 60v0M38 60v0"/>'),
    (82, "Showers", f'{RAISED_CLOUD}<path d="M22 50l-3 9M34 50l-3 9M46 50l-3 9"/>'),
    (86, "Snow", f'{RAISED_CLOUD}<path d="M20 52v0M32 52v0M44 52v0M26 60v0M38 60v0"/>'),
    (99, "Thunderstorm", f'{RAISED_CLOUD}<path d="M34 42l-8 10h10l-6 10"/>'),
)


def _condition(code: int) -> tuple[str, str]:
    return next((name, drawing) for last, name, drawing in CONDITIONS if code <= last)


def weather_name(code: int) -> str:
    return _condition(code)[0]


def weather_icon(code: int, size: int, night: bool = False) -> Markup:
    drawing = _condition(code)[1].replace("{sky}", MOON if night else SUN)
    return Markup(
        f'<svg width="{size}" height="{size}" viewBox="0 0 64 64" fill="white" stroke="black" '
        f'stroke-width="4" stroke-linecap="round" stroke-linejoin="round">{drawing}</svg>'
    )

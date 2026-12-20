"""Dutch translations for the Home screen."""

DUTCH = {
    # Calendar
    "Today": "Vandaag",
    "Tomorrow": "Morgen",
    "All day": "Hele dag",
    "Nothing planned": "Niets gepland",
    "Calendar unavailable": "Agenda niet beschikbaar",
    # Weather
    "Weather unavailable": "Weer niet beschikbaar",
    "Clear": "Helder",
    "Partly cloudy": "Half bewolkt",
    "Cloudy": "Bewolkt",
    "Fog": "Mist",
    "Drizzle": "Motregen",
    "Rain": "Regen",
    "Showers": "Buien",
    "Snow": "Sneeuw",
    "Thunderstorm": "Onweer",
    "Light": "Licht",
    "Medium": "Matig",
    "Heavy": "Zwaar",
    # Days
    "Monday": "Maandag",
    "Tuesday": "Dinsdag",
    "Wednesday": "Woensdag",
    "Thursday": "Donderdag",
    "Friday": "Vrijdag",
    "Saturday": "Zaterdag",
    "Sunday": "Zondag",
    # Months
    "January": "januari",
    "February": "februari",
    "March": "maart",
    "April": "april",
    "May": "mei",
    "June": "juni",
    "July": "juli",
    "August": "augustus",
    "September": "september",
    "October": "oktober",
    "November": "november",
    "December": "december",
}


def dutch(text: str) -> str:
    """Translate a phrase, or else each word in it. Unknown words stay as they are."""
    return DUTCH.get(text) or " ".join(DUTCH.get(word, word) for word in text.split())

"""Shared vocabulary: names, units, tones and formatting.

One place for every user-facing label so the same thing always has the same
word across pages.
"""

import datetime as dt
import html

CROP_NAMES = {"tomato": "Tomato", "rice": "Rice", "groundnut": "Groundnut"}

LANGUAGES = {"en": "English", "ta": "தமிழ் · Tamil", "hi": "हिन्दी · Hindi"}

# Sensor metrics, in the order the app always shows them.
METRICS = {
    "soil_moisture": {"label": "Soil moisture", "unit": "%", "icon": "droplet", "decimals": 1},
    "temperature": {"label": "Temperature", "unit": "°C", "icon": "thermometer", "decimals": 1},
    "humidity": {"label": "Humidity", "unit": "%", "icon": "droplets", "decimals": 1},
    "rain_forecast_mm": {"label": "Rain forecast", "unit": "mm", "icon": "cloud_rain", "decimals": 0},
}

# Rule-engine alert codes -> tone, icon, short English title.
ALERTS = {
    "IRRIGATE_NOW": {"tone": "warn", "icon": "droplet", "title": "Irrigate now"},
    "DELAY_IRRIGATION": {"tone": "warn", "icon": "cloud_rain", "title": "Hold irrigation"},
    "OVER_IRRIGATION": {"tone": "warn", "icon": "droplets", "title": "Stop irrigating"},
    "HEAT_STRESS": {"tone": "crit", "icon": "flame", "title": "Heat stress"},
    "FLOOD_RISK": {"tone": "crit", "icon": "waves", "title": "Flood risk"},
    "DISEASE_FAVOURABLE": {"tone": "warn", "icon": "microscope", "title": "Disease-friendly weather"},
    "OK": {"tone": "good", "icon": "check", "title": "No action needed"},
}

TONE_RANK = {"good": 0, "warn": 1, "crit": 2}
TONE_LABEL = {"good": "Healthy", "warn": "Needs attention", "crit": "At risk"}
TONE_ICON = {"good": "check", "warn": "alert", "crit": "octagon", "info": "info", "neutral": "info"}

# Environmental risk levels -> tone.
LEVEL_TONE = {"Low": "good", "Moderate": "warn", "High": "crit"}
LEVEL_PRIORITY = {"High": "Act now", "Moderate": "Watch closely", "Low": "Routine care"}

# Model health status -> tone.
HEALTH_TONE = {"Healthy": "good", "Needs Attention": "warn", "Unhealthy": "crit"}
HEALTH_LABEL = {"Healthy": "Healthy", "Needs Attention": "Needs attention", "Unhealthy": "Unhealthy"}

RISKS = {
    "Heat Risk": {"icon": "flame", "metric": "temperature", "scale": (10, 50), "inverse": False},
    "Drought Risk": {"icon": "droplet", "metric": "soil_moisture", "scale": (0, 100), "inverse": True},
    "Humidity Risk": {"icon": "droplets", "metric": "humidity", "scale": (0, 100), "inverse": False},
    "Heavy Rainfall Risk": {"icon": "cloud_rain", "metric": "rain_forecast_mm", "scale": (0, 80), "inverse": False},
}

_CONDITION_OVERRIDES = {
    "Spider_mites Two-spotted_spider_mite": "Spider mites (two-spotted)",
    "Tomato_Yellow_Leaf_Curl_Virus": "Yellow leaf curl virus",
    "Tomato_mosaic_virus": "Mosaic virus",
}

SUPPORTED_CROPS = ["Groundnut", "Pepper", "Potato", "Rice", "Tomato"]


def esc(value):
    """Escape any text that goes into custom HTML."""
    return html.escape(str(value), quote=True)


def split_label(label):
    """'Tomato___Early_blight' -> ('Tomato', 'Early blight')."""
    label = str(label or "")
    crop, _, condition = label.partition("___") if "___" in label else ("", "", label)
    condition = _CONDITION_OVERRIDES.get(condition, condition)
    condition = " ".join(condition.replace("_", " ").split())
    if condition:
        condition = condition[0].upper() + condition[1:].lower()
    crop = " ".join(crop.replace("_", " ").split()).title()
    return crop, condition


def alerts_tone(codes):
    """Worst tone among a list of alert codes ('good' when there are none)."""
    tones = [ALERTS.get(code, {}).get("tone", "warn") for code in codes or []]
    return max(tones, key=TONE_RANK.get) if tones else "good"


def fmt_num(value, decimals=1):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "–"
    if decimals == 0:
        return f"{number:,.0f}"
    return f"{number:,.{decimals}f}"


def fmt_metric(key, value):
    meta = METRICS[key]
    return fmt_num(value, meta["decimals"])


def greeting(now):
    hour = now.hour
    if 5 <= hour < 12:
        return "Good morning"
    if 12 <= hour < 17:
        return "Good afternoon"
    return "Good evening"


def fmt_clock(moment):
    """'6:42 pm'."""
    return moment.strftime("%I:%M %p").lstrip("0").lower()


def fmt_day(moment):
    """'Tuesday, 8 December'."""
    return f"{moment.strftime('%A')}, {moment.day} {moment.strftime('%B')}"


def time_ago(moment, now):
    seconds = max(0, (now - moment).total_seconds())
    if seconds < 45:
        return "just now"
    minutes = seconds / 60
    if minutes < 60:
        return f"{int(round(minutes))} min ago"
    hours = minutes / 60
    if hours < 24:
        return f"{int(round(hours))} h ago"
    days = hours / 24
    if days < 7:
        return f"{int(round(days))} d ago"
    return f"{moment.day} {moment.strftime('%b')}"


def parse_ts(value):
    """Parse the ISO timestamps the backend stores (UTC)."""
    try:
        moment = dt.datetime.fromisoformat(str(value))
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=dt.timezone.utc)
    return moment

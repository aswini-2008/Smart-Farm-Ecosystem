"""Session state, data loading and time zones for every page."""

import datetime as dt
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

import farm_core

from .labels import parse_ts

LIVE_INTERVAL_S = 5


# ----------------------------------------------------------------- settings
def crop():
    return st.session_state.get("crop", "tomato")


def lang():
    return st.session_state.get("lang", "en")


def live():
    return bool(st.session_state.get("live", False))


def live_every():
    """run_every value for live fragments (None when live mode is off)."""
    return LIVE_INTERVAL_S if live() else None


# ----------------------------------------------------------------- time
def user_tz():
    """The visitor's time zone (from the browser), falling back to UTC."""
    name = st.context.timezone
    if name:
        try:
            return ZoneInfo(name)
        except Exception:
            pass
    offset = st.context.timezone_offset
    if offset is not None:
        return dt.timezone(dt.timedelta(minutes=-int(offset)))
    return dt.timezone.utc


def now():
    return dt.datetime.now(user_tz())


def local(moment):
    return moment.astimezone(user_tz()) if moment else None


# ----------------------------------------------------------------- data
@st.cache_data(ttl=3600, show_spinner=False)
def crops():
    return farm_core.get_json("crops")


def take_reading():
    """Take a fresh sensor reading for the selected crop (logged to history)."""
    data = farm_core.get_json("advice", {"crop": crop(), "lang": lang()})
    data["taken_at"] = dt.datetime.now(dt.timezone.utc)
    st.session_state["latest"] = data
    return data


def history_frame(limit=100):
    """Sensor history, oldest first, with timestamps in the visitor's zone."""
    rows = farm_core.get_json("history", {"limit": limit})
    frame = pd.DataFrame(rows)
    if frame.empty:
        return frame
    frame["ts"] = pd.to_datetime(frame["ts"], utc=True, errors="coerce")
    frame = frame.dropna(subset=["ts"]).sort_values("ts")
    frame["ts"] = frame["ts"].dt.tz_convert(user_tz())
    return frame.reset_index(drop=True)


def diagnoses(limit=100):
    """Saved diagnoses, newest first, enriched with crop/condition/status."""
    from .labels import HEALTH_TONE, split_label

    rows = farm_core.get_json("diagnosis-history", {"limit": limit})
    out = []
    for row in rows:
        crop_name, condition = split_label(row.get("label"))
        try:
            status = farm_core.crop_health(row.get("label", ""))["health_status"]
        except Exception:
            status = "Unhealthy"
        moment = parse_ts(row.get("ts"))
        out.append({
            **row,
            "crop": crop_name,
            "condition": condition,
            "status": status,
            "tone": HEALTH_TONE.get(status, "crit"),
            "when": local(moment),
        })
    return out


import os
import sqlite3
import json
from datetime import datetime, timezone

# Defaults to farm.db in the folder the server is started from.
# Set FARM_DB_PATH to store it somewhere else (e.g. on a hosted server).
DB_PATH = os.environ.get("FARM_DB_PATH", "farm.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:

        # Existing sensor readings table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL,
                crop TEXT NOT NULL,
                soil_moisture REAL,
                temperature REAL,
                humidity REAL,
                rain_forecast_mm REAL,
                alerts TEXT NOT NULL,
                synced INTEGER DEFAULT 0
            )
        """)

        # New AI diagnosis history table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS diagnoses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL,
                filename TEXT NOT NULL,
                label TEXT NOT NULL,
                confidence REAL NOT NULL
            )
        """)


def save_entry(crop: str, reading: dict, alerts: list[str]):
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO readings
               (ts, crop, soil_moisture, temperature, humidity,
                rain_forecast_mm, alerts)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                datetime.now(timezone.utc).isoformat(),
                crop,
                reading["soil_moisture"],
                reading["temperature"],
                reading["humidity"],
                reading["rain_forecast_mm"],
                json.dumps(alerts)
            ),
        )


def fetch_history(limit: int = 100):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM readings ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()

    out = []

    for r in rows:
        d = dict(r)
        d["alerts"] = json.loads(d["alerts"])
        out.append(d)

    return out


# Save AI diagnosis
def save_diagnosis(filename: str, label: str, confidence: float):
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO diagnoses
               (ts, filename, label, confidence)
               VALUES (?, ?, ?, ?)""",
            (
                datetime.now(timezone.utc).isoformat(),
                filename,
                label,
                confidence
            ),
        )


# Retrieve AI diagnosis history
def fetch_diagnosis_history(limit: int = 100):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM diagnoses ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()

    return [dict(r) for r in rows]

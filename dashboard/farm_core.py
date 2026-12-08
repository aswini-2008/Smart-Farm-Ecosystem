"""Backend access for the Streamlit dashboard.

The dashboard can talk to the backend in two ways:

* **HTTP mode** - call the FastAPI service (``backend.main``) over HTTP.
  This is what runs on a laptop that starts the backend separately with
  ``uvicorn backend.main:app`` and the dashboard with
  ``streamlit run dashboard/app.py``.

* **In-process mode** - run the exact same backend logic inside the
  Streamlit process, with no separate server. This is what a single-process
  host such as Streamlit Community Cloud uses, because it can only run one
  command.

Which mode is used is decided once, automatically:

1. ``SMART_FARM_INPROCESS=1`` (or true/yes/on) forces in-process mode;
   ``0``/false/no/off forces HTTP mode.
2. Otherwise, if ``SMART_FARM_API_URL`` is set, HTTP mode is used.
3. Otherwise the default local backend is probed once. If it answers,
   HTTP mode is used (the laptop setup); if not, in-process mode is used
   (a host with no separate backend).

So the laptop workflow keeps using the HTTP backend unchanged, and a host
like Streamlit Community Cloud just works with no configuration.
"""

import os
import sys
import threading
import uuid

# Make the project packages (edge, backend, ai_models) importable no matter
# which folder the app is started from.
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

# Default backend address for HTTP mode.
DEFAULT_API = os.environ.get(
    "SMART_FARM_API_URL", "http://127.0.0.1:8000"
).rstrip("/")


class BackendError(Exception):
    """Any failure talking to the backend, in either mode."""


# --------------------------------------------------------------------------
# MODE SELECTION
# --------------------------------------------------------------------------

def _flag(name):
    return os.environ.get(name, "").strip().lower()


def _backend_reachable(url, timeout=2.0):
    import requests

    try:
        requests.get(f"{url}/", timeout=timeout)
        return True
    except Exception:
        return False


def _resolve_use_http():
    forced = _flag("SMART_FARM_INPROCESS")
    if forced in ("1", "true", "yes", "on"):
        return False
    if forced in ("0", "false", "no", "off"):
        return True

    # An explicitly configured API URL means "use that backend".
    if os.environ.get("SMART_FARM_API_URL"):
        return True

    # Nothing configured: use the local backend if it is running, else
    # fall back to running the backend logic in-process.
    return _backend_reachable(DEFAULT_API)


_USE_HTTP = None


def _use_http():
    global _USE_HTTP
    if _USE_HTTP is None:
        _USE_HTTP = _resolve_use_http()
    return _USE_HTTP


def mode():
    """Return 'http' or 'in-process' for display/debugging."""
    return "http" if _use_http() else "in-process"


# --------------------------------------------------------------------------
# IN-PROCESS BACKEND
# --------------------------------------------------------------------------

_DB_READY = False


def _ensure_db():
    global _DB_READY
    if not _DB_READY:
        from backend import db

        db.init_db()
        _DB_READY = True


def _dispatch_get(endpoint, params):
    _ensure_db()

    from backend import db
    from edge.sensors.simulator import read_sensors
    from edge.rules.engine import evaluate, CROPS
    from edge.advisory.messages import to_text
    from edge.rules.environmental_risk import assess_environmental_risks
    from edge.rules.recommendations import generate_farmer_recommendations

    if endpoint == "crops":
        return list(CROPS.keys())

    if endpoint == "advice":
        crop = params.get("crop", "tomato")
        lang = params.get("lang", "en")
        if crop not in CROPS:
            raise BackendError(
                f"Unsupported crop. Choose from {list(CROPS)}"
            )
        reading = read_sensors()
        codes = evaluate(reading, crop)
        db.save_entry(crop, reading.to_dict(), codes)
        return {
            "crop": crop,
            "reading": reading.to_dict(),
            "alerts": codes,
            "messages": [to_text(c, lang) for c in codes]
            or [to_text("OK", lang)],
        }

    if endpoint == "history":
        return db.fetch_history(int(params.get("limit", 100)))

    if endpoint == "diagnosis-history":
        return db.fetch_diagnosis_history(int(params.get("limit", 100)))

    if endpoint == "environmental-risks":
        reading = read_sensors()
        result = assess_environmental_risks(reading)
        return {
            "sensor_readings": reading.to_dict(),
            "overall_risk": result["overall_risk"],
            "risks": result["risks"],
        }

    if endpoint == "farmer-recommendations":
        reading = read_sensors()
        risk_result = assess_environmental_risks(reading)
        return {
            "sensor_readings": reading.to_dict(),
            "overall_risk": risk_result["overall_risk"],
            "recommendations": generate_farmer_recommendations(risk_result),
        }

    raise BackendError(f"Unknown endpoint: {endpoint}")


def _inprocess_diagnose(filename, data):
    _ensure_db()

    from PIL import UnidentifiedImageError

    from backend import db
    from ai_models.prediction import predict_disease

    if not data:
        raise BackendError("Uploaded image is empty")

    temp_dir = os.path.join(_REPO_ROOT, "temp")
    os.makedirs(temp_dir, exist_ok=True)

    safe_name = os.path.basename(filename or "upload.jpg")
    extension = os.path.splitext(safe_name)[1] or ".jpg"
    image_path = os.path.join(temp_dir, f"{uuid.uuid4().hex}{extension}")

    try:
        with open(image_path, "wb") as image:
            image.write(data)

        try:
            result = predict_disease(image_path)
        except UnidentifiedImageError:
            raise BackendError(
                "Could not read the image. Please upload a valid "
                "JPG or PNG file."
            )

        db.save_diagnosis(
            filename=safe_name,
            label=result["label"],
            confidence=result["confidence"],
        )

        return {
            "filename": safe_name,
            "crop": result["crop"],
            "label": result["label"],
            "condition": result["condition"],
            "category": result["category"],
            "health_status": result["health_status"],
            "confidence": result["confidence"],
            "low_confidence": result["low_confidence"],
            "top_predictions": result.get("top_predictions", []),
            "recommendation": result["recommendation"],
            "message": "Diagnosis saved successfully",
            "disclaimer": (
                "AI prediction is an initial indication, not a "
                "confirmed field diagnosis."
            ),
        }
    finally:
        if os.path.exists(image_path):
            os.remove(image_path)


# --------------------------------------------------------------------------
# MODEL WARM-UP (in-process mode only)
# --------------------------------------------------------------------------

_WARMUP = {"thread": None, "error": None}


def model_state():
    """'remote' (HTTP backend owns the model), 'ready', 'loading', 'error' or 'cold'."""
    if _use_http():
        return "remote"
    module = sys.modules.get("ai_models.prediction")
    if module is not None and "predict_disease" in vars(module):
        return "ready"
    thread = _WARMUP["thread"]
    if thread is not None and thread.is_alive():
        return "loading"
    if _WARMUP["error"]:
        return "error"
    return "cold"


def warm_up_model():
    """Load the TensorFlow model in the background so the first scan is fast."""
    if model_state() in ("remote", "ready", "loading"):
        return

    def _load():
        try:
            import ai_models.prediction  # noqa: F401  (loads the model)
            _WARMUP["error"] = None
        except Exception as exc:  # surfaced through model_state()
            _WARMUP["error"] = str(exc)

    thread = threading.Thread(target=_load, name="smartfarm-model-warmup", daemon=True)
    _WARMUP["thread"] = thread
    thread.start()


# --------------------------------------------------------------------------
# RULES (pure functions from the project's edge package)
# --------------------------------------------------------------------------

def rules():
    """Crop profiles and rule thresholds, so the UI draws the real limits."""
    from edge.rules import engine
    from edge.rules import environmental_risk as risk

    return {
        "crops": engine.CROPS,
        "rain_delay_mm": engine.RAIN_DELAY_MM,
        "flood_rain_mm": engine.FLOOD_RAIN_MM,
        "disease_humidity": engine.DISEASE_HUMIDITY,
        "disease_temp_range": engine.DISEASE_TEMP_RANGE,
        "risk": {
            "Heat Risk": risk.HEAT_THRESHOLDS,
            "Drought Risk": risk.DROUGHT_THRESHOLDS,
            "Humidity Risk": risk.HUMIDITY_THRESHOLDS,
            "Heavy Rainfall Risk": risk.RAINFALL_THRESHOLDS,
        },
    }


def evaluate_zones(reading, lang="en"):
    """Run every crop's rules against one reading (for the farm map)."""
    from edge.sensors.simulator import Reading
    from edge.rules.engine import evaluate, CROPS
    from edge.advisory.messages import to_text

    sample = Reading(
        soil_moisture=reading["soil_moisture"],
        temperature=reading["temperature"],
        humidity=reading["humidity"],
        rain_forecast_mm=reading["rain_forecast_mm"],
    )
    zones = {}
    for crop in CROPS:
        codes = evaluate(sample, crop)
        zones[crop] = {
            "alerts": codes,
            "messages": [to_text(c, lang) for c in codes] or [to_text("OK", lang)],
        }
    return zones


def crop_health(label):
    """Health category for a saved model label, without loading TensorFlow."""
    from ai_models.health import get_crop_health

    return get_crop_health(label)


# --------------------------------------------------------------------------
# PUBLIC INTERFACE (mirrors the FastAPI endpoints)
# --------------------------------------------------------------------------

def get_json(endpoint, params=None):
    """GET an endpoint and return parsed JSON, in whichever mode is active."""
    params = params or {}
    try:
        if _use_http():
            import requests

            response = requests.get(
                f"{DEFAULT_API}/{endpoint}", params=params, timeout=15
            )
            response.raise_for_status()
            return response.json()
        return _dispatch_get(endpoint, params)
    except BackendError:
        raise
    except Exception as exc:  # network error, bad response, etc.
        raise BackendError(str(exc)) from exc


def diagnose(filename, data, content_type=None):
    """Run disease detection on an uploaded image's bytes."""
    try:
        if content_type and not content_type.startswith("image/"):
            raise BackendError("Please upload an image file")

        if _use_http():
            import requests

            files = {
                "file": (
                    filename,
                    data,
                    content_type or "application/octet-stream",
                )
            }
            response = requests.post(
                f"{DEFAULT_API}/diagnose", files=files, timeout=120
            )
            if response.status_code != 200:
                raise BackendError(response.text)
            return response.json()

        return _inprocess_diagnose(filename, data)
    except BackendError:
        raise
    except Exception as exc:
        raise BackendError(str(exc)) from exc

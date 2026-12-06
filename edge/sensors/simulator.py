import random
from dataclasses import dataclass, asdict

@dataclass
class Reading:
    soil_moisture: float     # % volumetric water content
    temperature: float       # °C
    humidity: float          # % relative humidity
    rain_forecast_mm: float  # expected rain in next 24 h

    def to_dict(self):
        return asdict(self)

# Module-level state so consecutive readings drift smoothly
_state = {"soil": 40.0, "temp": 30.0, "hum": 60.0}

def _walk(value, step, lo, hi):
    value += random.uniform(-step, step)
    return max(lo, min(hi, value))

def read_sensors() -> Reading:
    _state["soil"] = _walk(_state["soil"], 6, 5, 90)
    _state["temp"] = _walk(_state["temp"], 1.5, 18, 46)
    _state["hum"] = _walk(_state["hum"], 5, 20, 98)
    return Reading(
        soil_moisture=round(_state["soil"], 1),
        temperature=round(_state["temp"], 1),
        humidity=round(_state["hum"], 1),
        rain_forecast_mm=random.choice([0, 0, 0, 0, 5, 12, 30, 60]),
    )
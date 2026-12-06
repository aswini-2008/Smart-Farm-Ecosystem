from edge.sensors.simulator import Reading

CROPS = {
    "tomato":    {"moisture_low": 30, "moisture_high": 60, "heat_max": 35},
    "rice":      {"moisture_low": 50, "moisture_high": 85, "heat_max": 38},
    "groundnut": {"moisture_low": 25, "moisture_high": 55, "heat_max": 36},
}

def evaluate(r: Reading, crop: str = "tomato") -> list[str]:
    if crop not in CROPS:
        raise ValueError(f"Unsupported crop: {crop}")
    c = CROPS[crop]
    alerts: list[str] = []

    # Irrigation decision
    if r.soil_moisture < c["moisture_low"]:
        if r.rain_forecast_mm >= 10:
            alerts.append("DELAY_IRRIGATION")
        else:
            alerts.append("IRRIGATE_NOW")
    elif r.soil_moisture > c["moisture_high"]:
        alerts.append("OVER_IRRIGATION")

    # Heat stress
    if r.temperature > c["heat_max"]:
        alerts.append("HEAT_STRESS")

    # Flood risk: heavy rain coming onto already saturated soil
    if r.rain_forecast_mm >= 50 and r.soil_moisture > c["moisture_high"]:
        alerts.append("FLOOD_RISK")

    # Conditions that favour fungal disease
    if r.humidity > 85 and 20 <= r.temperature <= 30:
        alerts.append("DISEASE_FAVOURABLE")

    return alerts
from edge.sensors.simulator import Reading
from edge.rules.engine import evaluate

def test_dry_no_rain_irrigates():
    r = Reading(soil_moisture=20, temperature=30, humidity=50, rain_forecast_mm=0)
    assert "IRRIGATE_NOW" in evaluate(r, "tomato")

def test_dry_but_rain_delays():
    r = Reading(soil_moisture=20, temperature=30, humidity=50, rain_forecast_mm=20)
    assert "DELAY_IRRIGATION" in evaluate(r, "tomato")

def test_heat_stress():
    r = Reading(soil_moisture=40, temperature=41, humidity=50, rain_forecast_mm=0)
    assert "HEAT_STRESS" in evaluate(r, "tomato")

def test_flood_risk():
    r = Reading(soil_moisture=80, temperature=28, humidity=70, rain_forecast_mm=60)
    assert "FLOOD_RISK" in evaluate(r, "tomato")
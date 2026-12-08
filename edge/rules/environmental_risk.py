# Risk thresholds as (moderate, high). The dashboard draws these on its meters.
HEAT_THRESHOLDS = (35, 40)        # deg C; risk rises at or above
DROUGHT_THRESHOLDS = (25, 15)     # % soil moisture; risk rises at or BELOW
HUMIDITY_THRESHOLDS = (80, 90)    # % relative humidity; risk rises at or above
RAINFALL_THRESHOLDS = (30, 50)    # mm forecast; risk rises at or above


def assess_environmental_risks(reading):
    """
    Analyse simulated sensor readings and identify environmental risks.
    Risk levels: Low, Moderate, High.
    """

    risks = []

    # 1. Heat Risk
    if reading.temperature >= HEAT_THRESHOLDS[1]:
        risks.append({
            "risk": "Heat Risk",
            "level": "High",
            "value": reading.temperature,
            "message": "Very high temperature detected. Crops may experience heat stress."
        })
    elif reading.temperature >= HEAT_THRESHOLDS[0]:
        risks.append({
            "risk": "Heat Risk",
            "level": "Moderate",
            "value": reading.temperature,
            "message": "Temperature is elevated. Monitor crops for heat stress."
        })
    else:
        risks.append({
            "risk": "Heat Risk",
            "level": "Low",
            "value": reading.temperature,
            "message": "Temperature is within the normal monitoring range."
        })

    # 2. Drought Risk
    if reading.soil_moisture <= DROUGHT_THRESHOLDS[1]:
        risks.append({
            "risk": "Drought Risk",
            "level": "High",
            "value": reading.soil_moisture,
            "message": "Soil moisture is very low. Crops may experience water stress."
        })
    elif reading.soil_moisture <= DROUGHT_THRESHOLDS[0]:
        risks.append({
            "risk": "Drought Risk",
            "level": "Moderate",
            "value": reading.soil_moisture,
            "message": "Soil moisture is low. Monitor irrigation requirements."
        })
    else:
        risks.append({
            "risk": "Drought Risk",
            "level": "Low",
            "value": reading.soil_moisture,
            "message": "Soil moisture is within the normal monitoring range."
        })

    # 3. High Humidity Risk
    if reading.humidity >= HUMIDITY_THRESHOLDS[1]:
        risks.append({
            "risk": "Humidity Risk",
            "level": "High",
            "value": reading.humidity,
            "message": "Very high humidity may increase the risk of fungal diseases."
        })
    elif reading.humidity >= HUMIDITY_THRESHOLDS[0]:
        risks.append({
            "risk": "Humidity Risk",
            "level": "Moderate",
            "value": reading.humidity,
            "message": "Humidity is elevated. Monitor crops for disease symptoms."
        })
    else:
        risks.append({
            "risk": "Humidity Risk",
            "level": "Low",
            "value": reading.humidity,
            "message": "Humidity is within the normal monitoring range."
        })

    # 4. Heavy Rainfall Risk
    if reading.rain_forecast_mm >= RAINFALL_THRESHOLDS[1]:
        risks.append({
            "risk": "Heavy Rainfall Risk",
            "level": "High",
            "value": reading.rain_forecast_mm,
            "message": "Heavy rainfall is forecast. Check field drainage and flood risk."
        })
    elif reading.rain_forecast_mm >= RAINFALL_THRESHOLDS[0]:
        risks.append({
            "risk": "Heavy Rainfall Risk",
            "level": "Moderate",
            "value": reading.rain_forecast_mm,
            "message": "Significant rainfall is forecast. Monitor field conditions."
        })
    else:
        risks.append({
            "risk": "Heavy Rainfall Risk",
            "level": "Low",
            "value": reading.rain_forecast_mm,
            "message": "No significant rainfall risk detected."
        })

    # Determine the overall environmental risk
    priority = {"Low": 1, "Moderate": 2, "High": 3}

    overall_risk = max(
        risks,
        key=lambda item: priority[item["level"]]
    )["level"]

    return {
        "overall_risk": overall_risk,
        "risks": risks
    }


def generate_farmer_recommendations(risk_result):
    """
    Generate farmer-friendly recommendations
    based on environmental risk levels.
    """

    recommendations = []

    for risk in risk_result["risks"]:

        risk_name = risk["risk"]
        level = risk["level"]

        # HEAT RISK
        if risk_name == "Heat Risk":

            if level == "High":
                message = (
                    "High temperature detected. Monitor crops during "
                    "the hottest hours, maintain suitable soil moisture, "
                    "and consider mulching to reduce soil water loss."
                )

            elif level == "Moderate":
                message = (
                    "Temperature is increasing. Monitor crop leaves "
                    "for heat stress and check irrigation requirements."
                )

            else:
                message = (
                    "Temperature is within the monitoring range. "
                    "Continue regular crop observation."
                )

        # DROUGHT RISK
        elif risk_name == "Drought Risk":

            if level == "High":
                message = (
                    "Very low soil moisture detected. Inspect the soil "
                    "and provide irrigation according to crop requirements "
                    "and soil conditions."
                )

            elif level == "Moderate":
                message = (
                    "Soil moisture is decreasing. Check the root-zone "
                    "moisture and plan irrigation if required."
                )

            else:
                message = (
                    "Soil moisture is within the monitoring range. "
                    "Continue checking soil conditions."
                )

        # HUMIDITY RISK
        elif risk_name == "Humidity Risk":

            if level == "High":
                message = (
                    "Very high humidity detected. Inspect leaves for "
                    "fungal symptoms, improve airflow where possible, "
                    "and avoid unnecessary overhead irrigation."
                )

            elif level == "Moderate":
                message = (
                    "Humidity is elevated. Monitor crops for leaf spots "
                    "and other possible disease symptoms."
                )

            else:
                message = (
                    "Humidity is within the monitoring range. "
                    "Continue regular crop health monitoring."
                )

        # HEAVY RAINFALL RISK
        elif risk_name == "Heavy Rainfall Risk":

            if level == "High":
                message = (
                    "Heavy rainfall is forecast. Check drainage channels, "
                    "protect vulnerable areas, and avoid unnecessary "
                    "irrigation. Monitor fields for waterlogging."
                )

            elif level == "Moderate":
                message = (
                    "Significant rainfall is forecast. Check field drainage "
                    "and monitor soil water levels."
                )

            else:
                message = (
                    "No significant rainfall risk detected. "
                    "Continue normal field monitoring."
                )

        else:
            continue

        recommendations.append({
            "risk": risk_name,
            "level": level,
            "recommendation": message
        })

    return recommendations

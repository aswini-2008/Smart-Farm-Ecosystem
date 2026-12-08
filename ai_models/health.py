"""Crop health categories for model labels.

Kept free of TensorFlow so the dashboard can describe saved diagnoses
(for example on the history page) without loading the model.
"""


def get_crop_health(label):

    # Extract crop name
    crop, condition = label.split("___", 1)

    normalized = condition.lower()

    # Healthy crop
    if "healthy" in normalized:
        category = "Healthy"
        status = "Healthy"
        recommendation = (
            "Your crop appears healthy. Continue regular monitoring "
            "and maintain proper irrigation and crop care."
        )

    # Nutrient deficiency
    elif "nutrition_deficiency" in normalized:
        category = "Nutrient Deficiency"
        status = "Needs Attention"
        recommendation = (
            "Possible nutrient deficiency detected. Check soil health "
            "and conduct a soil test before applying suitable fertilizer."
        )

    # Pest infestation
    elif "spider_mites" in normalized:
        category = "Pest Infestation"
        status = "Needs Attention"
        recommendation = (
            "Possible spider mite infestation detected. Inspect the "
            "underside of leaves and seek locally approved pest-control guidance."
        )

    # Other disease classes
    else:
        category = "Disease"
        status = "Unhealthy"
        recommendation = (
            "Possible crop disease detected. Remove severely affected "
            "plant material where appropriate, avoid wetting leaves during "
            "irrigation, and seek crop-specific disease management advice."
        )

    return {
        "crop": crop,
        "condition": condition,
        "category": category,
        "health_status": status,
        "recommendation": recommendation
    }

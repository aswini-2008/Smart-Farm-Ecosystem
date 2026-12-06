

import os
import tensorflow as tf
import numpy as np
import json

# Paths are resolved relative to this file, so the app works
# no matter which folder the server is started from.
MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saved_models")

# Model file path
MODEL_PATH = os.path.join(MODELS_DIR, "SmartFarm_EfficientNetB0_Final.keras")

# Class names file path
CLASS_PATH = os.path.join(MODELS_DIR, "class_names.json")

# Predictions below this confidence (%) are flagged as uncertain,
# so the user is asked to retake the photo instead of trusting the label.
LOW_CONFIDENCE_THRESHOLD = float(os.environ.get("LOW_CONFIDENCE_THRESHOLD", "70"))

# Load trained model
model = tf.keras.models.load_model(MODEL_PATH)

# Load class names
with open(CLASS_PATH, "r") as file:
    class_names = json.load(file)

print("Smart Farm AI model loaded successfully!")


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


def predict_disease(image_path):

    # Load and resize image
    img = tf.keras.utils.load_img(
        image_path,
        target_size=(224, 224)
    )

    # Convert image to array
    img_array = tf.keras.utils.img_to_array(img)

    # Add batch dimension
    img_array = np.expand_dims(img_array, axis=0)

    # Predict using EfficientNetB0
    predictions = model.predict(img_array, verbose=0)

    # Find highest prediction
    predicted_index = int(np.argmax(predictions[0]))

    predicted_class = class_names[predicted_index]

    confidence = float(predictions[0][predicted_index]) * 100

    # Get crop health information
    health_info = get_crop_health(predicted_class)

    return {
        "label": predicted_class,
        "confidence": round(confidence, 2),
        "low_confidence": confidence < LOW_CONFIDENCE_THRESHOLD,
        **health_info
    }

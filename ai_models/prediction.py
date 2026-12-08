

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


# Crop health categories live in a TensorFlow-free module so the dashboard
# can reuse them; re-exported here so existing imports keep working.
from ai_models.health import get_crop_health  # noqa: E402,F401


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

    # The three most likely conditions, for transparency in the UI.
    top_indices = np.argsort(predictions[0])[::-1][:3]
    top_predictions = [
        {
            "label": class_names[int(i)],
            "confidence": round(float(predictions[0][int(i)]) * 100, 2),
        }
        for i in top_indices
    ]

    # Get crop health information
    health_info = get_crop_health(predicted_class)

    return {
        "label": predicted_class,
        "confidence": round(confidence, 2),
        "low_confidence": confidence < LOW_CONFIDENCE_THRESHOLD,
        "top_predictions": top_predictions,
        **health_info
    }

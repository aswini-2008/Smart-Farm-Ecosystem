
import tensorflow as tf
import numpy as np
import json
import os

# 1. Load the trained model
MODEL_PATH = "ai_models/saved_models/SmartFarm_EfficientNetB0_Final.keras"

model = tf.keras.models.load_model(MODEL_PATH)

# 2. Load the class names
with open("ai_models/saved_models/class_names.json", "r") as file:
    class_names = json.load(file)

print("Model loaded successfully!")

# 3. Give the tomato image path
IMAGE_PATH = "ai_models/sample_images/tomato_leaf.jpg"

# 4. Check whether the image exists
if not os.path.exists(IMAGE_PATH):
    print("Image not found! Check the image path.")
else:
    # 5. Load and resize the image
    img = tf.keras.utils.load_img(
        IMAGE_PATH,
        target_size=(224, 224)
    )

    # 6. Convert image into an array
    img_array = tf.keras.utils.img_to_array(img)

    # 7. Add batch dimension
    img_array = np.expand_dims(img_array, axis=0)

    # 8. Make prediction
    predictions = model.predict(img_array, verbose=0)

    # 9. Find the highest prediction
    predicted_index = np.argmax(predictions[0])
    predicted_class = class_names[predicted_index]

    confidence = predictions[0][predicted_index] * 100

    # 10. Display the result
    print("\n----- SMART FARM AI PREDICTION -----")
    print("Predicted class:", predicted_class)
    print("Confidence:", round(float(confidence), 2), "%")

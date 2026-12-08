
import os
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from PIL import UnidentifiedImageError

from edge.sensors.simulator import read_sensors
from edge.rules.engine import evaluate, CROPS
from edge.advisory.messages import to_text

from backend import db
from ai_models.prediction import predict_disease
from edge.rules.environmental_risk import assess_environmental_risks
from edge.rules.recommendations import generate_farmer_recommendations
# -------------------------------
# DATABASE INITIALIZATION
# -------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


# -------------------------------
# FASTAPI APPLICATION
# -------------------------------

app = FastAPI(
    title="Smart Farm API",
    lifespan=lifespan,
    telemetry={
        "tracing": False,
        "metrics": False,
        "logs": False
    }
)

# Browser frontends on other addresses (e.g. a hosted website) may call
# this API only if their address is listed here. Comma-separated.
# Default allows a local frontend dev server on port 3000.
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "ALLOWED_ORIGINS", "http://localhost:3000"
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -------------------------------
# CROP LIST
# -------------------------------

@app.get("/crops")
def crops():
    return list(CROPS.keys())


# -------------------------------
# SENSOR READINGS AND ADVISORY
# -------------------------------

@app.get("/advice")
def advice(crop: str = "tomato", lang: str = "en"):

    if crop not in CROPS:
        raise HTTPException(
            400,
            f"Unsupported crop. Choose from {list(CROPS)}"
        )

    reading = read_sensors()
    codes = evaluate(reading, crop)

    db.save_entry(
        crop,
        reading.to_dict(),
        codes
    )

    return {
        "crop": crop,
        "reading": reading.to_dict(),
        "alerts": codes,
        "messages": [
            to_text(c, lang) for c in codes
        ] or [to_text("OK", lang)]
    }


# -------------------------------
# SENSOR HISTORY
# -------------------------------

@app.get("/history")
def history(limit: int = 100):

    return db.fetch_history(limit)


# -------------------------------
# AI CROP DISEASE DETECTION
# -------------------------------


@app.post("/diagnose")
async def diagnose(file: UploadFile = File(...)):

    # Check uploaded file type
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            400,
            "Please upload an image file"
        )

    os.makedirs("temp", exist_ok=True)

    filename = os.path.basename(
        file.filename or "upload.jpg"
    )

    # Unique temp name so simultaneous uploads with the same
    # filename never overwrite each other.
    extension = os.path.splitext(filename)[1] or ".jpg"
    image_path = os.path.join("temp", f"{uuid.uuid4().hex}{extension}")

    try:
        contents = await file.read()

        if not contents:
            raise HTTPException(
                400,
                "Uploaded image is empty"
            )

        with open(image_path, "wb") as image:
            image.write(contents)

        # Predict crop condition
        try:
            result = predict_disease(image_path)
        except UnidentifiedImageError:
            raise HTTPException(
                400,
                "Could not read the image. Please upload a valid JPG or PNG file."
            )

        # Save prediction in SQLite
        db.save_diagnosis(
            filename=filename,
            label=result["label"],
            confidence=result["confidence"]
        )

        # Return complete crop health information
        return {
            "filename": filename,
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
            "disclaimer": "AI prediction is an initial indication, not a confirmed field diagnosis."
        }

    finally:
        if os.path.exists(image_path):
            os.remove(image_path)



# -------------------------------
# AI DIAGNOSIS HISTORY
# -------------------------------

@app.get("/diagnosis-history")
def diagnosis_history(limit: int = 100):

    return db.fetch_diagnosis_history(limit)

@app.get("/environmental-risks")
def environmental_risks():
    # Get simulated sensor readings
    reading = read_sensors()

    # Analyse environmental risks
    result = assess_environmental_risks(reading)

    return {
        "sensor_readings": reading.to_dict(),
        "overall_risk": result["overall_risk"],
        "risks": result["risks"]
    }
@app.get("/farmer-recommendations")
def farmer_recommendations():
    reading = read_sensors()

    risk_result = assess_environmental_risks(reading)

    recommendations = generate_farmer_recommendations(
        risk_result
    )

    return {
        "sensor_readings": reading.to_dict(),
        "overall_risk": risk_result["overall_risk"],
        "recommendations": recommendations
    }
# -------------------------------
# HOME
# -------------------------------

@app.get("/")
def home():

    return {
        "message": "Smart Farm Ecosystem API is running"
    }

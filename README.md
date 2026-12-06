# Smart Farm Ecosystem 🌱

A smart-farming assistant with two parts:

- **AI crop disease detection**: upload a photo of a leaf and an EfficientNetB0 model predicts the crop and its condition (26 classes across tomato, potato, pepper, rice and groundnut), with a farmer-friendly recommendation.
- **Farm monitoring**: simulated soil-moisture, temperature, humidity and rain sensors feed a rules engine that gives irrigation, heat-stress and flood-risk advice.

| Part | Folder | Tech |
|---|---|---|
| API | `backend/` | FastAPI, SQLite |
| AI model | `ai_models/` | TensorFlow / Keras |
| Rules and simulated sensors | `edge/` | Python |
| Dashboard (UI) | `dashboard/` | Streamlit |
| Tests | `tests/` | pytest |

## Run it locally

Needs **Python 3.13**. Run all commands from the project folder (the one with this README).

1. Create a virtual environment and install dependencies (first time only):

   ```powershell
   py -3.13 -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

   On macOS/Linux use `python3.13 -m venv .venv` and `source .venv/bin/activate`.

2. Start the API (terminal 1):

   ```powershell
   uvicorn backend.main:app --reload
   ```

   It runs at http://127.0.0.1:8000. Interactive API docs are at http://127.0.0.1:8000/docs.

3. Start the dashboard (terminal 2, venv activated):

   ```powershell
   streamlit run dashboard/app.py
   ```

   It opens at http://localhost:8501.

4. Run the tests:

   ```powershell
   pytest
   ```

## API endpoints

| Method | Path | What it does |
|---|---|---|
| POST | `/diagnose` | Upload a leaf image (form field `file`) and get the predicted crop, condition, confidence, `low_confidence` flag and recommendation |
| GET | `/diagnosis-history` | Past diagnoses |
| GET | `/crops` | Crops supported by the rules engine |
| GET | `/advice?crop=tomato&lang=en` | Sensor reading plus irrigation and heat advice |
| GET | `/history` | Past sensor readings |
| GET | `/environmental-risks` | Environmental risk assessment |
| GET | `/farmer-recommendations` | Recommendations based on current risks |

## Settings (optional)

Everything works with the defaults. You only need these settings when hosting.

| Variable | Default | Used by |
|---|---|---|
| `SMART_FARM_API_URL` | `http://127.0.0.1:8000` | Dashboard: where the API is |
| `FARM_DB_PATH` | `farm.db` | API: SQLite database file |
| `ALLOWED_ORIGINS` | `http://localhost:3000` | API: comma-separated web addresses allowed to call it from a browser |
| `LOW_CONFIDENCE_THRESHOLD` | `70` | API: below this confidence (%) a prediction is flagged as uncertain |

## The AI model

- Model file: `ai_models/saved_models/SmartFarm_EfficientNetB0_Final.keras` (input 224×224 RGB, raw 0–255 pixels)
- Class names: `ai_models/saved_models/class_names.json`
- Trained on Kaggle on a mix of PlantVillage (tomato, potato, bell pepper), a rice leaf disease dataset and a groundnut leaf dataset.
- Test accuracy: **96.4%** on 4,034 held-out images. Weakest classes are groundnut early leaf spot and rust (~75–77%) and the rice classes, which have few test images.

The datasets are too large for GitHub and are not in this repo. To rebuild the processed train/val/test split, put the raw datasets in `ai_models/datasets/raw/` and run:

```powershell
python ai_models/training/build_dataset.py
```

Predictions are an initial indication, not a confirmed field diagnosis.

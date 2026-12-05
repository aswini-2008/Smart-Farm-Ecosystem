
import time
import pandas as pd
import requests
import streamlit as st

# ==========================================
# CONFIGURATION
# ==========================================

API = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Smart Farm Ecosystem",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM DESIGN
# ==========================================


st.markdown("""
<style>

/* Main Background */
.stApp {
    background-color: #F0F8EF !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #DDEFE0 !important;
}

[data-testid="stSidebar"] * {
    color: #174B2B !important;
}

/* Headings */
h1, h2, h3, h4 {
    color: #174B2B !important;
    font-weight: 800 !important;
}

/* Main Text */
.stApp p,
.stApp label,
.stApp li {
    color: #245C38 !important;
}

/* Custom Title */
.main-title {
    color: #174B2B !important;
    font-size: 34px;
    font-weight: 850;
}

/* Subtitle */
.subtitle {
    color: #405B49 !important;
    font-size: 16px;
}

/* Metric Cards */
div[data-testid="stMetric"] {
    background: #EAF4E9 !important;
    border: 1px solid #DCEBDD;
    padding: 20px;
    border-radius: 14px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.03);
}

/* Metric Labels */
div[data-testid="stMetricLabel"] {
    color: #245C38 !important;
}

/* Metric Values */
div[data-testid="stMetricValue"] {
    color: #174B2B !important;
    font-weight: 800;
}

/* ==========================================
   LIGHT GREEN BUTTON THEME
========================================== */

/* Normal Buttons */
.stButton > button {
    background-color: #CDEFCB !important;
    color: #174B2B !important;
    border: 1px solid #A8D9AE !important;
    border-radius: 9px;
    font-weight: 700;
    transition: 0.3s ease;
}

/* Button Text */
.stButton > button p {
    color: #174B2B !important;
}

/* Button Hover */
.stButton > button:hover {
    background-color: #B6E3BA !important;
    color: #174B2B !important;
    border: 1px solid #83C991 !important;
}

/* Button Focus */
.stButton > button:focus {
    color: #174B2B !important;
    box-shadow: 0 0 0 2px #83C991 !important;
}

/* Sidebar Buttons */
[data-testid="stSidebar"] .stButton > button {
    background-color: #CDEFCB !important;
    color: #174B2B !important;
}

/* ==========================================
   SUCCESS AND WARNING MESSAGES
========================================== */

/* SUCCESS MESSAGE BOXES */
div[data-testid="stAlert"] {
    background-color: #CDEFCB !important;
    border: 1px solid #A8D9AE !important;
    border-radius: 10px !important;
}

/* Success message text */
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] div {
    color: #174B2B !important;
    font-weight: 600 !important;
}

/* Success message icon */
div[data-testid="stAlert"] svg {
    color: #245C38 !important;
}

/* Input Fields */
.stSelectbox div[data-baseweb="select"] {
    background-color: #F0F8EF !important;
    border-radius: 8px;
}

.stSelectbox div[data-baseweb="select"] * {
    color: #174B2B !important;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border: 1px solid #DCEBDD;
    border-radius: 10px;
}

/* File Uploader */
[data-testid="stFileUploader"] {
    background-color: #EAF4E9 !important;
    border: 1px dashed #83B98C;
    border-radius: 12px;
    padding: 10px;
}

</style>
""", unsafe_allow_html=True)



# ==========================================
# API HELPER
# ==========================================

def get_api_data(endpoint, params=None):

    response = requests.get(
        f"{API}/{endpoint}",
        params=params,
        timeout=15
    )

    response.raise_for_status()

    return response.json()


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("# 🌱 SmartFarm")

    st.caption("SMART AGRICULTURE ECOSYSTEM")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "🏠 Dashboard",
            "🌿 AI Disease Detection",
            "🌦️ Environmental Risk Monitoring",
            "💡 Farmer Recommendations",
            "📋 Diagnosis History",
            "📊 Sensor Analytics"
        ]
    )

    st.divider()

    st.markdown("### Farm Configuration")

    try:

        crops = get_api_data("crops")

    except requests.exceptions.RequestException as e:

        st.error("Backend connection failed.")
        st.caption(str(e))
        st.stop()

    crop = st.selectbox("Select Crop", crops)

    lang = st.selectbox(
        "Language",
        ["en", "ta", "hi"],
        format_func=lambda x: {
            "en": "English",
            "ta": "Tamil",
            "hi": "Hindi"
        }[x]
    )

    auto = st.checkbox("Auto-refresh every 5 seconds")

    st.divider()

    st.caption("Smart Farm Ecosystem")
    st.caption("AI Powered Agriculture")


# ==========================================
# FETCH SENSOR DATA
# ==========================================

if st.sidebar.button("🔄 Take New Reading") or auto:

    try:

        get_api_data(
            "advice",
            params={"crop": crop, "lang": lang}
        )

    except requests.exceptions.RequestException as e:

        st.error(f"Could not get new reading: {e}")


try:

    latest = get_api_data(
        "advice",
        params={"crop": crop, "lang": lang}
    )

except requests.exceptions.RequestException as e:

    st.error(f"Unable to retrieve sensor readings: {e}")
    st.stop()

reading = latest["reading"]


# ==========================================
# DASHBOARD PAGE
# ==========================================

if page == "🏠 Dashboard":

    st.markdown(
        '<div class="main-title">Farm Dashboard 🌾</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Monitor your farm and crop health in real time.</div>',
        unsafe_allow_html=True
    )

    st.write("")

    st.success(
        f"Backend connected | Selected crop: {crop}"
    )

    st.subheader("🌡️ Live Sensor Monitoring")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "💧 Soil Moisture",
        f"{reading['soil_moisture']}%"
    )

    c2.metric(
        "🌡️ Temperature",
        f"{reading['temperature']} °C"
    )

    c3.metric(
        "☁️ Humidity",
        f"{reading['humidity']}%"
    )

    c4.metric(
        "🌧️ Rain Forecast",
        f"{reading['rain_forecast_mm']} mm"
    )

    st.divider()

    st.subheader("🌱 Smart Farm Advisory")

    alerts = latest.get("alerts") or ["OK"]

    messages = latest.get("messages") or [
        "No advisory available."
    ]

    for code, message in zip(alerts, messages):

        if code == "OK":

            st.success(message)

        else:

            st.warning(message)

    st.divider()

    st.subheader("🚀 Farm Management")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("#### AI Crop Health")

        st.write(
            "Use the EfficientNetB0 model to identify "
            "crop diseases and visible health conditions."
        )

        if st.button("Open AI Disease Detection"):

            st.session_state["selected_page"] = (
                "🌿 AI Disease Detection"
            )

            st.rerun()

    with col2:

        st.markdown("#### Sensor Analytics")

        st.write(
            "View historical sensor readings and "
            "understand environmental changes."
        )

        if st.button("View Sensor Analytics"):

            st.session_state["selected_page"] = (
                "📊 Sensor Analytics"
            )

            st.rerun()


# ==========================================
# ENVIRONMENTAL RISK MONITORING
# ==========================================

elif page == "🌦️ Environmental Risk Monitoring":

    st.markdown(
        '<div class="main-title">Environmental Risk Monitoring 🌦️</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Monitor environmental conditions and identify potential risks affecting your crops.</div>',
        unsafe_allow_html=True
    )

    st.write("")

    if st.button("🔄 Analyse Environmental Risks"):

        with st.spinner(
            "Analysing environmental conditions..."
        ):

            try:

                risk_data = get_api_data(
                    "environmental-risks"
                )

                st.success(
                    "Environmental risk analysis completed!"
                )

                st.divider()

                st.subheader(
                    "🌍 Overall Environmental Risk"
                )

                overall_risk = risk_data["overall_risk"]

                if overall_risk == "High":

                    st.error(
                        f"🚨 Overall Environmental Risk: {overall_risk}"
                    )

                elif overall_risk == "Moderate":

                    st.warning(
                        f"⚠️ Overall Environmental Risk: {overall_risk}"
                    )

                else:

                    st.success(
                        f"✅ Overall Environmental Risk: {overall_risk}"
                    )

                st.divider()

                st.subheader(
                    "🌡️ Environmental Sensor Readings"
                )

                readings = risk_data["sensor_readings"]

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "💧 Soil Moisture",
                    f"{readings['soil_moisture']}%"
                )

                c2.metric(
                    "🌡️ Temperature",
                    f"{readings['temperature']} °C"
                )

                c3.metric(
                    "☁️ Humidity",
                    f"{readings['humidity']}%"
                )

                c4.metric(
                    "🌧️ Rain Forecast",
                    f"{readings['rain_forecast_mm']} mm"
                )

                st.divider()

                st.subheader(
                    "🔍 Individual Risk Analysis"
                )

                risks = risk_data["risks"]

                columns = st.columns(2)

                for index, risk in enumerate(risks):

                    with columns[index % 2]:

                        st.markdown(
                            f"### {risk['risk']}"
                        )

                        if risk["level"] == "High":

                            st.error("🚨 High Risk")

                        elif risk["level"] == "Moderate":

                            st.warning("⚠️ Moderate Risk")

                        else:

                            st.success("✅ Low Risk")

                        st.write(risk["message"])

                        st.caption(
                            f"Measured value: {risk['value']}"
                        )

                st.divider()

                st.subheader(
                    "💡 Environmental Risk Recommendations"
                )

                if overall_risk == "High":

                    st.error(
                        "Immediate attention is recommended. "
                        "Check the high-risk environmental conditions "
                        "and take suitable protective measures."
                    )

                elif overall_risk == "Moderate":

                    st.warning(
                        "Some environmental conditions need attention. "
                        "Monitor your farm regularly and take preventive measures."
                    )

                else:

                    st.success(
                        "Environmental conditions are currently within "
                        "the monitoring thresholds. Continue regular observation."
                    )

                st.caption(
                    "Risk levels are based on simulated sensor readings "
                    "and initial demonstration thresholds. They are not "
                    "confirmed field warnings."
                )

            except requests.exceptions.RequestException as e:

                st.error(
                    f"Could not analyse environmental risks: {e}"
                )

            except (KeyError, ValueError, TypeError) as e:

                st.error(
                    f"Unexpected API response: {e}"
                )


# ==========================================
# FARMER RECOMMENDATIONS
# ==========================================

elif page == "💡 Farmer Recommendations":

    st.markdown(
        '<div class="main-title">Farmer Recommendations 💡</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Get actionable farming recommendations based on environmental conditions.</div>',
        unsafe_allow_html=True
    )

    st.write("")

    if st.button("🌱 Generate Farmer Recommendations"):

        with st.spinner(
            "Generating recommendations for your farm..."
        ):

            try:

                recommendation_data = get_api_data(
                    "farmer-recommendations"
                )

                st.success(
                    "Farmer recommendations generated successfully!"
                )

                st.divider()

                # OVERALL RISK

                st.subheader(
                    "🌍 Overall Environmental Risk"
                )

                overall_risk = recommendation_data[
                    "overall_risk"
                ]

                if overall_risk == "High":

                    st.error(
                        f"🚨 Overall Risk: {overall_risk}"
                    )

                elif overall_risk == "Moderate":

                    st.warning(
                        f"⚠️ Overall Risk: {overall_risk}"
                    )

                else:

                    st.success(
                        f"✅ Overall Risk: {overall_risk}"
                    )

                # SENSOR READINGS

                st.divider()

                st.subheader(
                    "🌡️ Current Environmental Conditions"
                )

                readings = recommendation_data[
                    "sensor_readings"
                ]

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "💧 Soil Moisture",
                    f"{readings['soil_moisture']}%"
                )

                c2.metric(
                    "🌡️ Temperature",
                    f"{readings['temperature']} °C"
                )

                c3.metric(
                    "☁️ Humidity",
                    f"{readings['humidity']}%"
                )

                c4.metric(
                    "🌧️ Rain Forecast",
                    f"{readings['rain_forecast_mm']} mm"
                )

                # INDIVIDUAL RECOMMENDATIONS

                st.divider()

                st.subheader(
                    "🌱 Recommended Farming Actions"
                )

                recommendations = recommendation_data[
                    "recommendations"
                ]

                for index, item in enumerate(
                    recommendations,
                    start=1
                ):

                    with st.container(border=True):

                        st.markdown(
                            f"### {index}. {item['risk']}"
                        )

                        level = item["level"]

                        if level == "High":

                            st.error("🚨 High Risk")

                        elif level == "Moderate":

                            st.warning("⚠️ Moderate Risk")

                        else:

                            st.success("✅ Low Risk")

                        st.write(
                            item["recommendation"]
                        )

                # GENERAL GUIDANCE

                st.divider()

                st.subheader(
                    "📌 General Farming Guidance"
                )

                if overall_risk == "High":

                    st.error(
                        "One or more environmental risks are high. "
                        "Prioritise protective actions and inspect "
                        "your field conditions."
                    )

                elif overall_risk == "Moderate":

                    st.warning(
                        "Some environmental conditions need attention. "
                        "Follow the recommendations and monitor your farm."
                    )

                else:

                    st.success(
                        "Environmental conditions are currently within "
                        "the monitoring thresholds. Continue regular observation."
                    )

                st.caption(
                    "These recommendations are generated using simulated "
                    "sensor readings and demonstration thresholds. "
                    "Verify field conditions before taking farming actions."
                )

            except requests.exceptions.RequestException as e:

                st.error(
                    f"Could not generate recommendations: {e}"
                )

            except (KeyError, ValueError, TypeError) as e:

                st.error(
                    f"Unexpected API response: {e}"
                )


# ==========================================
# AI DISEASE DETECTION
# ==========================================

elif page == "🌿 AI Disease Detection":

    st.markdown(
        '<div class="main-title">AI Crop Health Monitoring 🌿</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Upload a crop leaf image. Our EfficientNetB0 model "
        "will analyse the image and identify its predicted condition."
    )

    uploaded_file = st.file_uploader(
        "Choose a crop leaf image",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_file:

        st.image(
            uploaded_file,
            caption="Uploaded Crop Leaf",
            width=400
        )

        if st.button("🔍 Analyse Crop Health"):

            with st.spinner(
                "AI model is analysing your crop image..."
            ):

                try:

                    files = {
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type
                        )
                    }

                    response = requests.post(
                        f"{API}/diagnose",
                        files=files,
                        timeout=120
                    )

                    if response.status_code == 200:

                        result = response.json()

                        st.success(
                            "Crop analysis completed!"
                        )

                        st.divider()

                        st.subheader(
                            "🌱 Crop Information"
                        )

                        col1, col2 = st.columns(2)

                        col1.metric(
                            "Crop Name",
                            result.get("crop", "Unknown")
                        )

                        col2.metric(
                            "Health Status",
                            result.get("health_status", "Unknown")
                        )

                        st.subheader(
                            "🔬 AI Prediction"
                        )

                        st.write(
                            "**Predicted Condition:**",
                            result.get(
                                "condition",
                                result["label"]
                            )
                        )

                        st.write(
                            "**Category:**",
                            result.get("category", "Unknown")
                        )

                        st.write(
                            "**Model Prediction:**",
                            result["label"]
                        )

                        st.metric(
                            "Prediction Confidence",
                            f"{float(result['confidence']):.2f}%"
                        )

                        health_status = result.get(
                            "health_status",
                            "Unknown"
                        )

                        if health_status == "Healthy":

                            st.success(
                                "🌿 Your crop is classified as healthy!"
                            )

                        elif health_status == "Needs Attention":

                            st.warning(
                                "⚠️ Your crop needs attention."
                            )

                        else:

                            st.error(
                                "🚨 An unhealthy crop condition was predicted."
                            )

                        st.divider()

                        st.subheader(
                            "💡 Farmer Recommendation"
                        )

                        st.info(
                            result.get(
                                "recommendation",
                                "No recommendation available."
                            )
                        )

                        st.caption(
                            result.get(
                                "disclaimer",
                                "AI predictions are preliminary indications, "
                                "not confirmed field diagnoses."
                            )
                        )

                        st.caption(
                            f"Image analysed: {result['filename']}"
                        )

                        st.success(
                            "Diagnosis successfully saved in the database."
                        )

                    else:

                        st.error(
                            f"Prediction failed: {response.text}"
                        )

                except requests.exceptions.RequestException as e:

                    st.error(
                        f"Backend connection error: {e}"
                    )

                except (KeyError, ValueError) as e:

                    st.error(
                        f"Unexpected prediction response: {e}"
                    )


# ==========================================
# AI DIAGNOSIS HISTORY
# ==========================================

elif page == "📋 Diagnosis History":

    st.markdown(
        '<div class="main-title">AI Diagnosis History 📋</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Review previously diagnosed crop images "
        "and their AI prediction results."
    )

    if st.button("🔄 Refresh Diagnosis History"):

        st.rerun()

    try:

        diagnosis_data = get_api_data(
            "diagnosis-history",
            params={"limit": 100}
        )

        diagnosis_df = pd.DataFrame(
            diagnosis_data
        )

        if not diagnosis_df.empty:

            diagnosis_df["ts"] = pd.to_datetime(
                diagnosis_df["ts"],
                errors="coerce"
            )

            diagnosis_df = diagnosis_df.sort_values(
                "ts",
                ascending=False
            )

            c1, c2 = st.columns(2)

            c1.metric(
                "Total Diagnoses",
                len(diagnosis_df)
            )

            c2.metric(
                "Latest Prediction",
                str(diagnosis_df.iloc[0]["label"])
            )

            st.divider()

            display_df = diagnosis_df[
                ["ts", "filename", "label", "confidence"]
            ].copy()

            display_df.columns = [
                "Diagnosis Date",
                "Image Name",
                "Predicted Condition",
                "Confidence (%)"
            ]

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No diagnosis records found yet."
            )

    except requests.exceptions.RequestException as e:

        st.error(
            f"Could not load diagnosis history: {e}"
        )


# ==========================================
# SENSOR ANALYTICS
# ==========================================

elif page == "📊 Sensor Analytics":

    st.markdown(
        '<div class="main-title">Sensor Analytics 📊</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Track environmental conditions and "
        "historical sensor readings."
    )

    try:

        history_data = get_api_data(
            "history",
            params={"limit": 100}
        )

        hist = pd.DataFrame(
            history_data
        )

        if not hist.empty:

            hist["ts"] = pd.to_datetime(
                hist["ts"],
                errors="coerce"
            )

            hist = hist.dropna(
                subset=["ts"]
            )

            hist = hist.sort_values(
                "ts"
            ).set_index("ts")

            st.subheader(
                "💧 Soil Moisture History"
            )

            st.line_chart(
                hist[["soil_moisture"]]
            )

            st.subheader(
                "🌡️ Temperature History"
            )

            st.line_chart(
                hist[["temperature"]]
            )

            st.subheader(
                "☁️ Humidity History"
            )

            st.line_chart(
                hist[["humidity"]]
            )

            st.divider()

            st.subheader(
                "Complete Sensor Records"
            )

            st.dataframe(
                hist.reset_index(),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No sensor history available."
            )

    except requests.exceptions.RequestException as e:

        st.error(
            f"Could not load sensor history: {e}"
        )


# ==========================================
# AUTO REFRESH
# ==========================================

if auto:

    time.sleep(5)

    st.rerun()

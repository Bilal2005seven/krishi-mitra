# services/pipeline.py
from services.sms_alert import send_sms_alert
from features.log_lat import FarmAnalyzer
from features.agent import recommend_crops, merge_recommendations
from features.llm_recommendation import llm_recommend
from features.doctor import detect_disease


# =========================
# ALERT ENGINE
# =========================
def generate_alerts(features: dict, rainfall_result: dict = None):
    alerts = []

    if features["rainfall"] < 5:
        alerts.append("🌱 Low rainfall expected - irrigation required")

    if features["temperature"] > 40:
        alerts.append("🔥 Heatwave alert - protect crops")

    if features.get("rain_probability", 0) > 0.7:
        alerts.append("🌧 Heavy rain expected - avoid irrigation")

    if features["humidity"] > 85:
        alerts.append("⚠️ High humidity - risk of fungal diseases")

    # ML-based rainfall prediction alerts
    if rainfall_result:
        if rainfall_result.get("rain_tomorrow") == "Yes":
            alerts.append("🌧 Rain likely tomorrow (ML prediction) - delay irrigation and protect crops")
        else:
            alerts.append("☀️ No rain predicted tomorrow (ML prediction) - irrigation may be needed")

    return alerts


# =========================
# MAIN PIPELINE
# =========================
def run_pipeline(user_input: dict):
    """
    Full AI pipeline:
    Weather + Soil → Features → ML → LLM → Disease → Alerts
    """

    # =========================
    # 1. Fetch Data (Weather + Soil)
    # =========================
    analyzer = FarmAnalyzer(user_input["lat"], user_input["lon"])
    analyzer.fetch_all()

    features = analyzer.get_features()

    # Override with user values if provided
    for key in ["N", "P", "K", "ph"]:
        if user_input.get(key) is not None:
            features[key] = user_input[key]

    # =========================
    # 2. ML Crop Recommendation
    # =========================
    ml_output = recommend_crops(features)

    # =========================
    # 3. LLM Recommendation
    # =========================
    llm_output = llm_recommend(features)

    # =========================
    # 4. Merge ML + LLM
    # =========================
    merged = merge_recommendations(ml_output, llm_output)

    # =========================
    # 5. Disease Detection (Optional)
    # =========================
    disease_result = None

    if user_input.get("image"):
        disease_result = detect_disease(user_input["image"])

    # =========================
    # 6. Alerts
    # =========================
    alerts = generate_alerts(features)

    # Send SMS only for critical weather alerts
    critical_alerts = []

    for alert in alerts:
        if "Heatwave" in alert or "Heavy rain" in alert:
            critical_alerts.append(alert)

    if critical_alerts:
        send_sms_alert("\n".join(critical_alerts))

    # =========================
    # 7. Final Response
    # =========================
    return {
        "final_crops": merged["final_crops"],
        "ml_recommendations": merged["ml"],
        "llm_recommendations": merged["llm"],
        "advisory": merged.get("explanation", ""),
        "disease": disease_result,
        "alerts": alerts
    }
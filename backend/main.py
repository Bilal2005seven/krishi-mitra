from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import shutil, os

from schemas.location_schema import LocationInput
from schemas.rainfall_schema import RainfallLocationInput

from features.log_lat import FarmAnalyzer
from features.doctor import detect_disease, chat_followup

from model.crop_recomm import predict_crop
from model.rainfall_recommend import predict_rain

from services.pipeline import generate_alerts, run_pipeline




app = FastAPI(title="OSIT API ")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message":"OSIT API  Running Successfully"}


# ----------------------------
# 1 Location intelligence
# ----------------------------
@app.post("/analyze-location")
def analyze_location(data: LocationInput):

    analyzer = FarmAnalyzer(data.lat, data.lon)
    analyzer.fetch_all()

    return analyzer.get_features()


# ----------------------------
# 2 ML Crop Prediction
# ----------------------------



@app.post("/crop-prediction")
def crop_prediction(data: LocationInput):

    # 1 fetch soil + weather
    analyzer = FarmAnalyzer(data.lat, data.lon)
    analyzer.fetch_all()

    features = analyzer.get_features()

    # 2 pass features into ML model
    crop = predict_crop([
        features["N"],
        features["P"],
        features["K"],
        features["temperature"],
        features["humidity"],
        features["ph"],
        features["rainfall"]
    ])

    return {
        "location": {
            "lat": data.lat,
            "lon": data.lon
        },
        "soil_weather_features": features,
        "recommended_crop": crop
    }


# ----------------------------
# 3 Alerts
# ----------------------------
@app.post("/alerts")
def alerts(data: LocationInput):

    analyzer = FarmAnalyzer(data.lat, data.lon)
    analyzer.fetch_all()

    # Basic soil+weather features for threshold alerts
    features = analyzer.get_features()

    # Rainfall ML features from Open-Meteo
    rainfall_features = analyzer.get_rainfall_model_features()

    # Run CatBoost rainfall prediction
    rainfall_result = predict_rain(rainfall_features)

    # Generate alerts using weather features + ML prediction
    alert_list = generate_alerts(features, rainfall_result)

    # Send ALL alerts via SMS
    if alert_list:
        try:
            from services.sms_alert import send_sms_alert
            sms_body = f"OSIT Farm Alert ({data.lat}, {data.lon}):\n" + "\n".join(alert_list)
            send_sms_alert(sms_body)
        except Exception as e:
            print(f"[WARN] SMS failed: {e}")

    return {
        "location": {"lat": data.lat, "lon": data.lon},
        "rainfall_prediction": rainfall_result,
        "alerts": alert_list
    }



@app.post("/predict-rainfall")
def predict_rainfall_api(data: RainfallLocationInput):

    analyzer = FarmAnalyzer(data.lat,data.lon)

    features = analyzer.get_rainfall_model_features()

    return predict_rain(features)


@app.post("/predict-with-image")
def predict_with_image(
    file: UploadFile = File(...)
):

    path = f"temp_{file.filename}"

    try:
        with open(path,"wb") as buffer:
            shutil.copyfileobj(file.file,buffer)

        result = detect_disease(path)

        return result

    finally:
        if os.path.exists(path):
            os.remove(path)


# ----------------------------
# 6 Doctor Chat Follow-up
# ----------------------------

class DoctorChatInput(BaseModel):
    question: str
    disease_context: dict = {}

@app.post("/doctor-chat")
def doctor_chat(data: DoctorChatInput):
    answer = chat_followup(data.disease_context, data.question)
    return {"answer": answer}
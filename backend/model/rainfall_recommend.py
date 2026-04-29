import os
import pickle
import numpy as np

model_path=os.path.join(
    os.path.dirname(__file__),
    "rainfall_model.sav"
)

model=pickle.load(open(model_path,"rb"))


def predict_rain(features):

    # Map RainToday to numeric
    rain_today_val = 1 if features.get("RainToday","No") == "Yes" else 0

    # All 21 features in training order:
    # 0-Location  1-MinTemp  2-MaxTemp  3-Rainfall
    # 4-Evaporation  5-Sunshine  6-WindGustDir  7-WindGustSpeed
    # 8-WindDir9am  9-WindDir3pm  10-WindSpeed9am  11-WindSpeed3pm
    # 12-Humidity9am  13-Humidity3pm  14-Pressure9am  15-Pressure3pm
    # 16-Cloud9am  17-Cloud3pm  18-Temp9am  19-Temp3pm  20-RainToday
    values=[
        0,                              # Location (encoded)
        features["MinTemp"],
        features["MaxTemp"],
        features["Rainfall"],
        features.get("Evaporation", 4.0),
        features["Sunshine"],
        0,                              # WindGustDir (encoded)
        features["WindGustSpeed"],
        0,                              # WindDir9am (encoded)
        0,                              # WindDir3pm (encoded)
        features["WindSpeed9am"],
        features["WindSpeed3pm"],
        features["Humidity9am"],
        features["Humidity3pm"],
        features["Pressure9am"],
        features["Pressure3pm"],
        features["Cloud9am"],
        features["Cloud3pm"],
        features["Temp9am"],
        features["Temp3pm"],
        rain_today_val                  # RainToday (0 or 1)
    ]

    arr=np.array(values).reshape(1,-1)

    pred=model.predict(arr)[0]

    if str(pred).lower() in ["1","yes","rain"]:
        return {
            "rain_tomorrow":"Yes",
            "advisory":"Rain likely. Delay irrigation and protect crops."
        }

    return {
        "rain_tomorrow":"No",
        "advisory":"No major rainfall expected. Irrigation may be needed."
    }
import os
import pickle
import pandas as pd


BASE_DIR = os.path.dirname(os.path.dirname(__file__))

model_path = os.path.join(BASE_DIR,"model","rain_model.pkl")
scaler_path = os.path.join(BASE_DIR,"model","scaler.pkl")
encoder_path = os.path.join(BASE_DIR,"model","encoders.pkl")


with open(model_path,"rb") as f:
    model = pickle.load(f)

with open(scaler_path,"rb") as f:
    scaler = pickle.load(f)

with open(encoder_path,"rb") as f:
    encoders = pickle.load(f)


def predict_rainfall(data):

    df = pd.DataFrame([data])

    for col, encoder in encoders.items():
        if col in df.columns:
            try:
                df[col] = encoder.transform(df[col])
            except:
                df[col] = -1


    df["RainToday"] = df["RainToday"].replace({
        "No":0,
        "Yes":1
    })


    X = scaler.transform(df)

    pred = model.predict(X)[0]
    prob = model.predict_proba(X)[0][1]


    return {
        "prediction":"Rain Expected" if pred==1 else "No Rain",
        "rain_probability":float(prob),
        "recommendation":
            "Delay irrigation; rain likely."
            if pred==1
            else
            "No rain expected; irrigation may be needed."
    }
from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import numpy as np
from risk_engine.risk_scoring import calculate_risk_level

app = FastAPI(title="Cyber Risk Prediction API")

# Load trained model
model = joblib.load("ml/cyber_risk_model.pkl")


class LoginFeatures(BaseModel):
    failed_logins_24h: int
    unique_countries_24h: int
    login_count_1h: int
    failure_ratio_24h: float
    public_ip_ratio_24h: float
    off_hours_logins_24h: int


@app.get("/")
def home():
    return {"message": "Cyber Risk Prediction API running"}


@app.post("/predict_risk")
def predict_risk(data: LoginFeatures):

    features = np.array([[
        data.failed_logins_24h,
        data.unique_countries_24h,
        data.login_count_1h,
        data.failure_ratio_24h,
        data.public_ip_ratio_24h,
        data.off_hours_logins_24h
    ]])

    prediction = model.predict(features)
    probability = model.predict_proba(features)[0][1]

    risk_prediction = int(prediction[0])
    risk_probability = float(probability)

    risk_score, risk_level = calculate_risk_level(risk_probability)

    return {
        "risk_prediction": risk_prediction,
        "risk_probability": risk_probability,
        "risk_score": risk_score,
        "risk_level": risk_level
    }
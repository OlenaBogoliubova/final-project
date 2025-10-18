from fastapi import FastAPI, Request
import joblib, logging, asyncio
from prometheus_client import Counter, Histogram, generate_latest
from app.drift_detector import check_drift

app = FastAPI(title="AI Quality Inference Service")

model = joblib.load("model/model.pkl")
logging.basicConfig(level=logging.INFO)

REQUEST_COUNT = Counter("api_requests_total", "Total number of API requests")
REQUEST_LATENCY = Histogram("api_latency_seconds", "Request latency")

@app.get("/metrics")
async def metrics():
    return generate_latest()

@app.post("/predict")
async def predict(request: Request):
    data = await request.json()
    REQUEST_COUNT.inc()
    with REQUEST_LATENCY.time():
        features = data.get("features")
        pred = model.predict([features])[0]
    logging.info(f"Input: {features} | Prediction: {pred}")
    drift = await check_drift(features)
    return {"prediction": pred, "drift_status": drift}

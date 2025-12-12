from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import joblib
import pandas as pd
import numpy as np
import json
import os
from datetime import datetime
import yaml
from monitoring import ModelMonitor
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response


app = FastAPI(
    title="Fraud Detection API with Monitoring",
    description="XGBoost-based fraud detection with real-time drift monitoring",
    version="1.0.0"
)

with open("config/config.yaml", 'r') as f:
    config = yaml.safe_load(f)

model = None
feature_names = None
monitor = ModelMonitor()
reference_data_path = "data/raw/reference_data.csv"

prediction_counter = Counter('predictions_total', 'Total number of predictions')
fraud_counter = Counter('fraud_predictions_total', 'Total number of fraud predictions')
prediction_latency = Histogram('prediction_latency_seconds', 'Prediction latency')

prediction_buffer = []
BUFFER_SIZE = 100


class Transaction(BaseModel):
    transaction_amount: float = Field(..., description="Transaction amount in dollars")
    transaction_hour: float = Field(..., ge=0, le=23, description="Hour of transaction (0-23)")
    day_of_week: float = Field(..., ge=0, le=6, description="Day of week (0-6)")
    merchant_category: float = Field(..., description="Merchant category code")
    card_present: float = Field(..., description="Card present indicator")
    online_transaction: float = Field(..., description="Online transaction indicator")
    international: float = Field(..., description="International transaction indicator")
    merchant_risk_score: float = Field(..., description="Merchant risk score")
    customer_age: float = Field(..., description="Customer age")
    account_age_days: float = Field(..., description="Account age in days")
    num_transactions_24h: float = Field(..., description="Number of transactions in last 24h")
    avg_transaction_amount: float = Field(..., description="Average transaction amount")
    distance_from_home: float = Field(..., description="Distance from home address")
    distance_from_last_transaction: float = Field(..., description="Distance from last transaction")
    time_since_last_transaction: float = Field(..., description="Time since last transaction")
    num_declined_24h: float = Field(..., description="Number of declined transactions in 24h")
    credit_limit_usage: float = Field(..., description="Credit limit usage percentage")
    num_addresses: float = Field(..., description="Number of addresses on file")
    num_cards: float = Field(..., description="Number of cards")
    velocity_score: float = Field(..., description="Transaction velocity score")


class PredictionResponse(BaseModel):
    prediction: int
    fraud_probability: float
    risk_level: str
    timestamp: str


class MonitoringResponse(BaseModel):
    drift_detected: bool
    drift_score: float
    drifted_features: List[Dict]
    report_path: str


@app.on_event("startup")
async def load_model():
    global model, feature_names
    
    model_path = os.path.join(config['paths']['model_dir'], 'fraud_detection_model.joblib')
    feature_path = os.path.join(config['paths']['model_dir'], 'feature_names.json')
    
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model not found at {model_path}. Please train the model first.")
    
    model = joblib.load(model_path)
    
    with open(feature_path, 'r') as f:
        feature_names = json.load(f)
    
    print("Model loaded successfully!")
    print(f"Features: {len(feature_names)}")


@app.get("/")
async def root():
    return {
        "message": "Fraud Detection API with Monitoring",
        "version": "1.0.0",
        "endpoints": {
            "predict": "/predict",
            "batch_predict": "/batch_predict",
            "health": "/health",
            "monitor": "/monitor",
            "metrics": "/metrics"
        }
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "timestamp": datetime.now().isoformat()
    }


@app.post("/predict", response_model=PredictionResponse)
async def predict(transaction: Transaction, background_tasks: BackgroundTasks):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    with prediction_latency.time():
        transaction_dict = transaction.dict()
        
        df = pd.DataFrame([transaction_dict])
        df = df[feature_names]
        
        prediction = model.predict(df)[0]
        probability = model.predict_proba(df)[0][1]
        
        prediction_counter.inc()
        if prediction == 1:
            fraud_counter.inc()
        
        if probability < 0.3:
            risk_level = "low"
        elif probability < 0.7:
            risk_level = "medium"
        else:
            risk_level = "high"
        
        prediction_data = transaction_dict.copy()
        prediction_data['prediction'] = int(prediction)
        prediction_data['prediction_proba'] = float(probability)
        prediction_data['timestamp'] = datetime.now().isoformat()
        prediction_buffer.append(prediction_data)
        
        if len(prediction_buffer) >= BUFFER_SIZE:
            background_tasks.add_task(check_drift)
        
        return PredictionResponse(
            prediction=int(prediction),
            fraud_probability=float(probability),
            risk_level=risk_level,
            timestamp=datetime.now().isoformat()
        )


@app.post("/batch_predict")
async def batch_predict(transactions: List[Transaction]):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    transaction_dicts = [t.dict() for t in transactions]
    df = pd.DataFrame(transaction_dicts)
    df = df[feature_names]
    
    predictions = model.predict(df)
    probabilities = model.predict_proba(df)[:, 1]
    
    results = []
    for i, (pred, prob) in enumerate(zip(predictions, probabilities)):
        if prob < 0.3:
            risk_level = "low"
        elif prob < 0.7:
            risk_level = "medium"
        else:
            risk_level = "high"
        
        results.append({
            "transaction_id": i,
            "prediction": int(pred),
            "fraud_probability": float(prob),
            "risk_level": risk_level
        })
        
        prediction_counter.inc()
        if pred == 1:
            fraud_counter.inc()
    
    return {"predictions": results, "total": len(results)}


@app.post("/monitor", response_model=MonitoringResponse)
async def trigger_monitoring():
    if not os.path.exists(reference_data_path):
        raise HTTPException(
            status_code=404,
            detail="Reference data not found. Please generate reference data first."
        )
    
    if len(prediction_buffer) < 50:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient data for monitoring. Need at least 50 predictions, got {len(prediction_buffer)}"
        )
    
    current_data = pd.DataFrame(prediction_buffer[-100:])
    
    results = monitor.monitor(reference_data_path, current_data)
    
    return MonitoringResponse(
        drift_detected=results['drift_summary']['dataset_drift_detected'],
        drift_score=results['drift_summary']['drift_score'],
        drifted_features=results['drift_summary']['drifted_features'],
        report_path=results['report_path']
    )


@app.get("/metrics")
async def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/stats")
async def get_stats():
    logs_path = os.path.join(config['paths']['logs_dir'], 'monitoring_log.json')
    
    stats = {
        "total_predictions": len(prediction_buffer),
        "buffer_size": BUFFER_SIZE,
        "monitoring_history_available": os.path.exists(logs_path)
    }
    
    if os.path.exists(logs_path):
        with open(logs_path, 'r') as f:
            logs = json.load(f)
            stats['total_monitoring_runs'] = len(logs)
            if logs:
                stats['last_monitoring'] = logs[-1]
    
    return stats


def check_drift():
    global prediction_buffer
    
    if len(prediction_buffer) >= BUFFER_SIZE:
        print(f"\nChecking drift with {len(prediction_buffer)} predictions...")
        
        current_data = pd.DataFrame(prediction_buffer[-BUFFER_SIZE:])
        
        try:
            results = monitor.monitor(reference_data_path, current_data)
            print("Drift check completed!")
        except Exception as e:
            print(f"Error during drift monitoring: {e}")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "api:app",
        host=config['api']['host'],
        port=config['api']['port'],
        reload=config['api']['reload']
    )

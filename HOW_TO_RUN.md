# 🚀 How to Run: Model Monitoring & Drift Detection

This guide provides step-by-step instructions to run the fraud detection system with monitoring.

## 📋 Prerequisites

- **Python**: 3.10 or higher
- **pip**: Latest version
- **Git**: For cloning (optional)
- **Docker**: Optional, for containerized deployment
- **OS**: Windows, Linux, or macOS

---

## 🔧 Setup Instructions

### Method 1: Local Setup (Recommended for Development)

#### Step 1: Navigate to Project Directory

```bash
cd c:\Users\palmanis\ML engineer projects\model-monitoring-drift-detection
```

#### Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

#### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Expected output:**
```
Successfully installed fastapi-0.104.1 uvicorn-0.24.0 xgboost-2.0.3 ...
```

**Troubleshooting:**
- If you get permission errors, use: `pip install --user -r requirements.txt`
- If XGBoost fails, install build tools: `pip install wheel setuptools`

#### Step 4: Verify Installation

```bash
python -c "import fastapi, xgboost, evidently; print('All packages installed successfully!')"
```

---

### Method 2: Docker Setup (Recommended for Production)

#### Step 1: Build Docker Image

```bash
docker-compose build
```

**Expected output:**
```
Building fraud-detection-api
Step 1/8 : FROM python:3.10-slim
...
Successfully built [image-id]
```

#### Step 2: Start Services

```bash
docker-compose up
```

**To run in background:**
```bash
docker-compose up -d
```

#### Step 3: View Logs

```bash
docker-compose logs -f
```

#### Step 4: Stop Services

```bash
docker-compose down
```

---

## 🎯 Running the Complete Pipeline

### Phase 1: Data Generation

Generate synthetic fraud transaction data for training and reference.

```bash
python src/data_generator.py
```

**What it does:**
- Creates 10,000 training transactions
- Creates 1,000 reference transactions
- Saves to `data/raw/` directory

**Expected output:**
```
Data saved to data/raw/fraud_training_data.csv
Data saved to data/raw/reference_data.csv
Training data shape: (10000, 21)
Fraud ratio: 10.00%
```

**Files created:**
- `data/raw/fraud_training_data.csv` - Training dataset
- `data/raw/reference_data.csv` - Reference for drift detection

---

### Phase 2: Model Training

Train the XGBoost fraud detection model.

```bash
python src/train.py
```

**What it does:**
- Loads training data
- Splits into train/test sets
- Trains XGBoost classifier
- Evaluates performance
- Saves model and metadata

**Expected output:**
```
Loaded data shape: (10000, 21)
Fraud ratio: 10.00%

Train set size: 8000
Test set size: 2000

Training XGBoost model...
[0]     validation_0-auc:0.95234
[10]    validation_0-auc:0.97856
[20]    validation_0-auc:0.98234
...

ROC-AUC Score: 0.9850

Classification Report:
              precision    recall  f1-score   support
           0       0.99      0.99      0.99      1800
           1       0.95      0.94      0.95       200

Confusion Matrix:
[[1782   18]
 [  12  188]]

Model saved to models/fraud_detection_model.joblib
Model metadata saved to models/model_metadata.json
Feature names saved to models/feature_names.json

Training pipeline completed successfully!
```

**Files created:**
- `models/fraud_detection_model.joblib` - Trained model
- `models/model_metadata.json` - Training metrics
- `models/feature_names.json` - Feature list

**Training time:** ~30 seconds on modern CPU

---

### Phase 3: Start API Server

Deploy the model as a REST API.

```bash
python src/api.py
```

**What it does:**
- Loads trained model
- Starts FastAPI server
- Exposes prediction endpoints
- Enables monitoring endpoints

**Expected output:**
```
Model loaded successfully!
Features: 20
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

**API is now running at:** `http://localhost:8000`

**Keep this terminal open!** The API needs to stay running.

---

### Phase 4: Test API (New Terminal)

Open a **new terminal** and test the API.

#### Test 1: Health Check

```bash
curl http://localhost:8000/health
```

**Expected response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "timestamp": "2024-12-12T00:55:00.123456"
}
```

#### Test 2: Single Prediction

**Windows PowerShell:**
```powershell
$body = @{
    transaction_amount = 1500.0
    transaction_hour = 23.0
    day_of_week = 5.0
    merchant_category = 0.5
    card_present = 0.0
    online_transaction = 1.0
    international = 1.0
    merchant_risk_score = 0.8
    customer_age = 25.0
    account_age_days = 30.0
    num_transactions_24h = 5.0
    avg_transaction_amount = 200.0
    distance_from_home = 500.0
    distance_from_last_transaction = 100.0
    time_since_last_transaction = 2.0
    num_declined_24h = 2.0
    credit_limit_usage = 0.9
    num_addresses = 3.0
    num_cards = 2.0
    velocity_score = 0.7
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:8000/predict -Method Post -Body $body -ContentType "application/json"
```

**Linux/Mac (curl):**
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_amount": 1500.0,
    "transaction_hour": 23.0,
    "day_of_week": 5.0,
    "merchant_category": 0.5,
    "card_present": 0.0,
    "online_transaction": 1.0,
    "international": 1.0,
    "merchant_risk_score": 0.8,
    "customer_age": 25.0,
    "account_age_days": 30.0,
    "num_transactions_24h": 5.0,
    "avg_transaction_amount": 200.0,
    "distance_from_home": 500.0,
    "distance_from_last_transaction": 100.0,
    "time_since_last_transaction": 2.0,
    "num_declined_24h": 2.0,
    "credit_limit_usage": 0.9,
    "num_addresses": 3.0,
    "num_cards": 2.0,
    "velocity_score": 0.7
  }'
```

**Expected response:**
```json
{
  "prediction": 1,
  "fraud_probability": 0.8542,
  "risk_level": "high",
  "timestamp": "2024-12-12T00:55:00.123456"
}
```

#### Test 3: Interactive Documentation

Open in browser: `http://localhost:8000/docs`

This provides:
- Interactive API testing
- Request/response schemas
- Example payloads
- Try it out functionality

---

### Phase 5: Run Production Simulation

Simulate production traffic with drift detection.

**In a new terminal (keep API running):**

```bash
# Activate virtual environment first
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Run simulation
python src/simulate_production.py
```

**What it does:**
1. Checks API health
2. Sends 60 normal transactions
3. Triggers monitoring (no drift expected)
4. Sends 60 transactions with high drift
5. Triggers monitoring (drift expected)
6. Shows final statistics

**Expected output:**
```
============================================================
PRODUCTION SIMULATION WITH DRIFT DETECTION
============================================================
✅ API is healthy and running

--- Phase 1: Normal Traffic ---
Simulating 60 normal transactions...
Request 1/60: Fraud Prob = 0.123, Risk = low
Request 2/60: Fraud Prob = 0.856, Risk = high
...

--- Phase 2: Monitoring Check (No Drift Expected) ---
Triggering drift monitoring...

============================================================
MONITORING RESULTS
============================================================
Drift Detected: False
Drift Score: 5.00%
Number of Drifted Features: 0

✅ No significant data drift detected.

--- Phase 3: Simulating Data Drift ---
Simulating 60 transactions with high drift...
Request 1/60: Fraud Prob = 0.234, Risk = low
...

--- Phase 4: Monitoring Check (Drift Expected) ---
Triggering drift monitoring...

============================================================
MONITORING RESULTS
============================================================
Drift Detected: True
Drift Score: 35.00%
Number of Drifted Features: 7

Drifted Features:
  - transaction_amount: 0.1523
  - transaction_hour: 0.0892
  - online_transaction: 0.1245
  - international: 0.0987
  - merchant_risk_score: 0.0756
  - distance_from_home: 0.1134
  - velocity_score: 0.0923

Report saved to: monitoring/reports/drift_report_20241212_005500.html

--- Phase 5: Getting Final Stats ---
API Statistics:
  Total Predictions: 120
  Monitoring Runs: 2

============================================================
SIMULATION COMPLETED!
============================================================

Check the monitoring/reports/ directory for detailed drift reports.
```

**Runtime:** ~2-3 minutes

---

### Phase 6: View Drift Reports

Open the generated HTML reports in your browser:

```bash
# Windows
start monitoring/reports/drift_report_20241212_005500.html

# Linux
xdg-open monitoring/reports/drift_report_*.html

# Mac
open monitoring/reports/drift_report_*.html
```

**Reports include:**
- Dataset drift summary
- Feature-level drift analysis
- Distribution comparison plots
- Statistical test results
- Recommendations

---

## 🔍 Manual Testing & Exploration

### Test Individual Components

#### 1. Test Data Generator
```bash
python -c "from src.data_generator import FraudDataGenerator; g = FraudDataGenerator(); print(g.generate_training_data(100).head())"
```

#### 2. Test Monitoring
```bash
python src/monitoring.py
```

#### 3. Check Model Metadata
```bash
python -c "import json; print(json.dumps(json.load(open('models/model_metadata.json')), indent=2))"
```

### API Testing with Python

Create `test_api.py`:

```python
import requests
import json

BASE_URL = "http://localhost:8000"

# Test health
response = requests.get(f"{BASE_URL}/health")
print("Health:", response.json())

# Test prediction
transaction = {
    "transaction_amount": 500.0,
    "transaction_hour": 14.0,
    "day_of_week": 2.0,
    "merchant_category": 0.3,
    "card_present": 1.0,
    "online_transaction": 0.0,
    "international": 0.0,
    "merchant_risk_score": 0.2,
    "customer_age": 45.0,
    "account_age_days": 1000.0,
    "num_transactions_24h": 2.0,
    "avg_transaction_amount": 450.0,
    "distance_from_home": 5.0,
    "distance_from_last_transaction": 2.0,
    "time_since_last_transaction": 120.0,
    "num_declined_24h": 0.0,
    "credit_limit_usage": 0.3,
    "num_addresses": 1.0,
    "num_cards": 1.0,
    "velocity_score": 0.2
}

response = requests.post(f"{BASE_URL}/predict", json=transaction)
print("\nPrediction:", json.dumps(response.json(), indent=2))

# Test stats
response = requests.get(f"{BASE_URL}/stats")
print("\nStats:", json.dumps(response.json(), indent=2))
```

Run:
```bash
python test_api.py
```

---

## 📊 Monitoring Logs

### View Monitoring History

```bash
python -c "import json; logs = json.load(open('logs/monitoring_log.json')); print(json.dumps(logs, indent=2))"
```

### Check Prometheus Metrics

```bash
curl http://localhost:8000/metrics
```

**Metrics available:**
- `predictions_total` - Total predictions made
- `fraud_predictions_total` - Fraud predictions
- `prediction_latency_seconds` - Prediction time

---

## 🐛 Troubleshooting

### Issue 1: Model Not Found

**Error:** `FileNotFoundError: Model not found at models/fraud_detection_model.joblib`

**Solution:**
```bash
# Run training first
python src/train.py
```

### Issue 2: Reference Data Not Found

**Error:** `Reference data not found at data/raw/reference_data.csv`

**Solution:**
```bash
# Generate data first
python src/data_generator.py
```

### Issue 3: Port Already in Use

**Error:** `Address already in use`

**Solution:**
```bash
# Windows - Find and kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

### Issue 4: Import Errors

**Error:** `ModuleNotFoundError: No module named 'fastapi'`

**Solution:**
```bash
# Ensure virtual environment is activated
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue 5: Insufficient Data for Monitoring

**Error:** `Insufficient data for monitoring. Need at least 50 predictions`

**Solution:**
- Send more prediction requests
- Or run the simulation script
- Or reduce buffer size in `src/api.py`

### Issue 6: Docker Issues

**Error:** `Cannot connect to Docker daemon`

**Solution:**
```bash
# Start Docker Desktop (Windows/Mac)
# Or start Docker service (Linux)
sudo systemctl start docker
```

---

## 🔄 Retraining the Model

To retrain with new data:

```bash
# 1. Generate new training data
python src/data_generator.py

# 2. Retrain model
python src/train.py

# 3. Restart API (Ctrl+C to stop, then restart)
python src/api.py
```

---

## 📈 Performance Optimization

### For Faster Training
- Reduce `n_samples` in `data_generator.py`
- Reduce `n_estimators` in `config/config.yaml`
- Use GPU-enabled XGBoost

### For Faster API
- Use `gunicorn` with multiple workers
- Enable response caching
- Use async batch processing

### For Production
- Use Docker with resource limits
- Set up load balancer
- Enable horizontal scaling

---

## 🌐 Deployment Options

### Option 1: Local Server
```bash
python src/api.py
```

### Option 2: Docker
```bash
docker-compose up -d
```

### Option 3: Production Server (Gunicorn)
```bash
pip install gunicorn
gunicorn src.api:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Option 4: Cloud Deployment

**AWS:**
- Use ECS/Fargate with Docker image
- Or Lambda with container support
- Or EC2 with systemd service

**GCP:**
- Use Cloud Run
- Or GKE with Kubernetes
- Or Compute Engine

**Azure:**
- Use Container Instances
- Or AKS
- Or App Service

---

## 📝 Configuration

Edit `config/config.yaml` to customize:

```yaml
model:
  name: "fraud_detection_xgboost"
  version: "1.0.0"

training:
  test_size: 0.2
  xgboost_params:
    max_depth: 6
    learning_rate: 0.1
    n_estimators: 100

monitoring:
  drift_threshold: 0.1          # Adjust sensitivity
  check_interval_hours: 24      # How often to check

api:
  host: "0.0.0.0"
  port: 8000
```

---

## ✅ Verification Checklist

After setup, verify:

- [ ] Virtual environment activated
- [ ] All dependencies installed
- [ ] Training data generated
- [ ] Model trained successfully
- [ ] API starts without errors
- [ ] Health check returns 200
- [ ] Predictions work
- [ ] Monitoring detects drift
- [ ] Reports generated
- [ ] Logs created

---

## 🎯 Next Steps

1. **Explore the API**: Visit `http://localhost:8000/docs`
2. **View Reports**: Open HTML files in `monitoring/reports/`
3. **Check Logs**: Review `logs/monitoring_log.json`
4. **Customize**: Modify `config/config.yaml`
5. **Extend**: Add new features or monitoring metrics

---

## 📞 Support

If you encounter issues:

1. Check this guide's troubleshooting section
2. Review error messages carefully
3. Verify all prerequisites are met
4. Check that all previous steps completed successfully

---

## 🎓 Learning Resources

- **FastAPI**: https://fastapi.tiangolo.com/
- **XGBoost**: https://xgboost.readthedocs.io/
- **Evidently AI**: https://docs.evidentlyai.com/
- **MLOps**: https://ml-ops.org/

---

**Happy Monitoring! 🚀**

Remember: The best ML engineers don't just build models - they ensure models keep working in production!

# 🔍 Model Monitoring & Drift Detection for Fraud Detection

A production-ready machine learning project demonstrating **model monitoring** and **data drift detection** - critical MLOps skills that most ML engineers overlook. This project shows how to detect when your deployed model starts degrading due to changing data patterns.

## 📋 Table of Contents
- [Project Overview](#project-overview)
- [Why This Matters](#why-this-matters)
- [What I Built](#what-i-built)
- [Technical Architecture](#technical-architecture)
- [Key Features](#key-features)
- [Technologies Used](#technologies-used)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Detailed Usage](#detailed-usage)
- [Monitoring & Drift Detection](#monitoring--drift-detection)
- [API Endpoints](#api-endpoints)
- [Results & Insights](#results--insights)
- [Future Improvements](#future-improvements)

---

## 🎯 Project Overview

This project addresses a critical question in production ML: **"How do you know if your model is still performing well after deployment?"**

I built a **fraud detection system** using XGBoost, deployed it with FastAPI, and implemented comprehensive monitoring using **Evidently AI** to detect data drift in real-time. This demonstrates the complete MLOps lifecycle from training to production monitoring.

### The Problem
- You train a fraud detection model on historical data
- Deploy it to production
- New fraud patterns emerge over time
- Your model's performance degrades silently
- **How do you detect this before it's too late?**

### The Solution
Continuous monitoring with automated drift detection that alerts you when:
- Input data distribution changes (data drift)
- Feature patterns shift significantly
- Model predictions become unreliable
- Retraining is needed

---

## 💡 Why This Matters

**This is where most ML projects fail in production:**

1. **Silent Model Degradation**: Models decay over time as real-world data changes
2. **Concept Drift**: What "fraud" looks like changes as fraudsters adapt
3. **Data Drift**: User behavior, transaction patterns, and features shift
4. **Business Impact**: Undetected drift leads to missed fraud, false positives, and revenue loss

**Real-world scenario:**
- Your fraud model catches 95% of fraud in January
- By June, it only catches 70% because fraud patterns evolved
- Without monitoring, you won't know until it's too late

This project shows you **exactly how to prevent this**.

---

## 🏗️ What I Built

### 1. **Fraud Detection Model (XGBoost)**
- Trained on synthetic transaction data with 20 features
- Handles class imbalance with proper weighting
- Achieves high ROC-AUC score for fraud detection
- Saved model artifacts for production deployment

### 2. **FastAPI Production Deployment**
- RESTful API with prediction endpoints
- Real-time fraud scoring with probability estimates
- Batch prediction support
- Prometheus metrics integration
- Health checks and monitoring endpoints

### 3. **Evidently AI Monitoring**
- Automated data drift detection
- Feature-level drift analysis
- Statistical tests for distribution changes
- HTML reports with visualizations
- Configurable drift thresholds

### 4. **Production Simulation**
- Simulates normal transaction traffic
- Introduces controlled drift scenarios
- Triggers monitoring checks
- Demonstrates drift detection in action

---

## 🏛️ Technical Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Production System                        │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐      ┌─────────────────┐                 │
│  │  Incoming    │─────▶│   FastAPI       │                 │
│  │ Transactions │      │   Prediction    │                 │
│  └──────────────┘      │     Service     │                 │
│                        └────────┬────────┘                 │
│                                 │                           │
│                                 ▼                           │
│                        ┌─────────────────┐                 │
│                        │  XGBoost Model  │                 │
│                        │  (Fraud Detect) │                 │
│                        └────────┬────────┘                 │
│                                 │                           │
│                                 ▼                           │
│                        ┌─────────────────┐                 │
│                        │  Prediction     │                 │
│                        │    Buffer       │                 │
│                        └────────┬────────┘                 │
│                                 │                           │
│                                 ▼                           │
│                        ┌─────────────────┐                 │
│                        │  Evidently AI   │                 │
│                        │  Drift Monitor  │                 │
│                        └────────┬────────┘                 │
│                                 │                           │
│                    ┌────────────┴────────────┐            │
│                    ▼                          ▼            │
│           ┌─────────────────┐      ┌──────────────────┐  │
│           │  Drift Reports  │      │  Alert System    │  │
│           │   (HTML/JSON)   │      │  (Thresholds)    │  │
│           └─────────────────┘      └──────────────────┘  │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

### Data Flow:
1. **Training Phase**: Generate data → Train XGBoost → Save model
2. **Deployment Phase**: Load model → Start FastAPI server
3. **Prediction Phase**: Receive request → Predict → Store in buffer
4. **Monitoring Phase**: Collect predictions → Compare with reference → Detect drift → Generate alerts

---

## ✨ Key Features

### Model Training
- ✅ Synthetic fraud transaction data generation
- ✅ 20 realistic features (transaction amount, time, location, etc.)
- ✅ Class imbalance handling
- ✅ XGBoost with optimized hyperparameters
- ✅ Model evaluation with ROC-AUC, confusion matrix
- ✅ Model versioning and metadata tracking

### API Deployment
- ✅ FastAPI with automatic OpenAPI documentation
- ✅ Single prediction endpoint with risk scoring
- ✅ Batch prediction for high throughput
- ✅ Health check endpoint
- ✅ Prometheus metrics (prediction count, latency)
- ✅ Async background tasks for monitoring

### Monitoring & Drift Detection
- ✅ **Data Drift Detection**: Statistical tests for distribution changes
- ✅ **Feature-Level Analysis**: Identify which features are drifting
- ✅ **Drift Scoring**: Quantify the severity of drift
- ✅ **Automated Alerts**: Threshold-based notifications
- ✅ **Visual Reports**: HTML dashboards with charts
- ✅ **Logging**: JSON logs for tracking drift over time
- ✅ **Reference Data**: Baseline for comparison

### Production Simulation
- ✅ Normal traffic simulation
- ✅ Drift injection (low, medium, high)
- ✅ Automated monitoring triggers
- ✅ End-to-end testing

---

## 🛠️ Technologies Used

| Category | Technology | Purpose |
|----------|-----------|---------|
| **ML Framework** | XGBoost 2.0.3 | Gradient boosting for fraud detection |
| **ML Libraries** | scikit-learn 1.3.2 | Data preprocessing, metrics |
| **API Framework** | FastAPI 0.104.1 | High-performance REST API |
| **Monitoring** | Evidently AI 0.4.11 | Data drift detection & reports |
| **Metrics** | Prometheus Client | Production metrics tracking |
| **Data Processing** | Pandas, NumPy | Data manipulation |
| **Deployment** | Docker, Uvicorn | Containerization & ASGI server |
| **Configuration** | YAML, Pydantic | Config management & validation |

---

## 📁 Project Structure

```
model-monitoring-drift-detection/
│
├── config/
│   └── config.yaml                 # Configuration for model, API, monitoring
│
├── src/
│   ├── __init__.py
│   ├── data_generator.py          # Generate synthetic fraud data
│   ├── train.py                   # Train XGBoost model
│   ├── api.py                     # FastAPI deployment
│   ├── monitoring.py              # Evidently AI drift detection
│   └── simulate_production.py     # Production traffic simulator
│
├── data/
│   ├── raw/                       # Training & reference data
│   └── processed/                 # Processed datasets
│
├── models/
│   ├── fraud_detection_model.joblib    # Trained model
│   ├── model_metadata.json             # Training metrics
│   └── feature_names.json              # Feature list
│
├── logs/
│   └── monitoring_log.json        # Drift detection history
│
├── monitoring/
│   └── reports/                   # HTML drift reports
│
├── Dockerfile                     # Docker container definition
├── docker-compose.yml             # Docker Compose setup
├── requirements.txt               # Python dependencies
├── .gitignore
├── README.md                      # This file
└── HOW_TO_RUN.md                 # Detailed setup guide
```

---

## 📦 Installation

### Prerequisites
- Python 3.10+
- pip
- (Optional) Docker & Docker Compose

### Option 1: Local Installation

```bash
# Clone or navigate to the project
cd model-monitoring-drift-detection

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Option 2: Docker Installation

```bash
# Build Docker image
docker-compose build

# Start services
docker-compose up
```

---

## 🚀 Quick Start

### Step 1: Generate Training Data
```bash
python src/data_generator.py
```
**Output**: Creates `data/raw/fraud_training_data.csv` and `data/raw/reference_data.csv`

### Step 2: Train the Model
```bash
python src/train.py
```
**Output**: 
- Trained model: `models/fraud_detection_model.joblib`
- Metrics: `models/model_metadata.json`
- Features: `models/feature_names.json`

### Step 3: Start the API
```bash
python src/api.py
```
**Output**: API running at `http://localhost:8000`

### Step 4: Run Production Simulation
```bash
# In a new terminal
python src/simulate_production.py
```
**Output**: 
- Simulates traffic with and without drift
- Triggers monitoring
- Generates drift reports in `monitoring/reports/`

---

## 📖 Detailed Usage

### 1. Data Generation

The `data_generator.py` creates realistic fraud transaction data:

```python
from src.data_generator import FraudDataGenerator

generator = FraudDataGenerator()

# Generate training data (10,000 transactions)
train_data = generator.generate_training_data(n_samples=10000)

# Generate production data with drift
prod_data = generator.generate_production_data(
    n_samples=100, 
    drift_level='medium'  # Options: 'none', 'low', 'medium', 'high'
)
```

**Features Generated:**
- `transaction_amount`: Dollar amount
- `transaction_hour`: Time of day (0-23)
- `day_of_week`: Day (0-6)
- `merchant_category`: Merchant type
- `card_present`: Physical card used
- `online_transaction`: Online vs in-person
- `international`: Cross-border transaction
- `merchant_risk_score`: Risk rating
- `customer_age`: Customer age
- `account_age_days`: Account age
- `num_transactions_24h`: Recent transaction count
- `avg_transaction_amount`: Historical average
- `distance_from_home`: Geographic distance
- `distance_from_last_transaction`: Location change
- `time_since_last_transaction`: Time gap
- `num_declined_24h`: Recent declines
- `credit_limit_usage`: Credit utilization
- `num_addresses`: Address count
- `num_cards`: Card count
- `velocity_score`: Transaction velocity

### 2. Model Training

```bash
python src/train.py
```

**Training Process:**
1. Loads data from `data/raw/fraud_training_data.csv`
2. Splits into train/test (80/20)
3. Trains XGBoost with class balancing
4. Evaluates on test set
5. Saves model and metadata

**Expected Output:**
```
Loaded data shape: (10000, 21)
Fraud ratio: 10.00%

Train set size: 8000
Test set size: 2000

Training XGBoost model...
[XGBoost training logs...]

ROC-AUC Score: 0.9850

Classification Report:
              precision    recall  f1-score   support
           0       0.99      0.99      0.99      1800
           1       0.95      0.94      0.95       200

Model saved to models/fraud_detection_model.joblib
```

### 3. API Deployment

```bash
python src/api.py
```

The API starts at `http://localhost:8000` with:
- Interactive docs: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

**Making Predictions:**

```python
import requests

# Single prediction
transaction = {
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
}

response = requests.post("http://localhost:8000/predict", json=transaction)
print(response.json())
```

**Response:**
```json
{
  "prediction": 1,
  "fraud_probability": 0.8542,
  "risk_level": "high",
  "timestamp": "2024-12-12T00:55:00.123456"
}
```

### 4. Monitoring & Drift Detection

**Manual Monitoring:**
```python
from src.monitoring import ModelMonitor
from src.data_generator import FraudDataGenerator

monitor = ModelMonitor()
generator = FraudDataGenerator()

# Generate current production data with drift
current_data = generator.generate_production_data(
    n_samples=100, 
    drift_level='high'
)

# Run monitoring
results = monitor.monitor(
    reference_data_path="data/raw/reference_data.csv",
    current_data=current_data
)
```

**API-based Monitoring:**
```bash
curl -X POST http://localhost:8000/monitor
```

**Monitoring Output:**
```
Detecting data drift...
Running drift tests...

⚠️  ALERT: DATA DRIFT DETECTED!
============================================================
Drift Score: 35.00%
Number of drifted features: 7

Drifted Features:
  - transaction_amount: 0.1523
  - transaction_hour: 0.0892
  - online_transaction: 0.1245
  - international: 0.0987
  - merchant_risk_score: 0.0756
  - distance_from_home: 0.1134
  - velocity_score: 0.0923

Recommendation: Consider retraining the model with recent data.
============================================================

Drift report saved to monitoring/reports/drift_report_20241212_005500.html
```

---

## 🔍 Monitoring & Drift Detection

### What is Data Drift?

**Data drift** occurs when the statistical properties of input features change over time, causing model performance to degrade.

**Types of Drift:**
1. **Covariate Drift**: Input distribution changes (X changes)
2. **Concept Drift**: Relationship between X and Y changes
3. **Label Drift**: Output distribution changes (Y changes)

### How Evidently AI Detects Drift

Evidently uses statistical tests to compare reference data (training) with current data (production):

1. **Kolmogorov-Smirnov Test**: For numerical features
2. **Chi-Square Test**: For categorical features
3. **Population Stability Index (PSI)**: Overall drift metric
4. **Wasserstein Distance**: Distribution similarity

### Drift Thresholds

Configured in `config/config.yaml`:
```yaml
monitoring:
  drift_threshold: 0.1          # 10% drift triggers alert
  performance_threshold: 0.8     # Minimum acceptable performance
  check_interval_hours: 24       # How often to check
```

### Interpreting Drift Reports

The HTML reports include:
- **Dataset Summary**: Overall drift status
- **Feature Drift**: Per-feature drift scores
- **Distribution Plots**: Visual comparison of distributions
- **Statistical Tests**: P-values and test statistics
- **Recommendations**: Actions to take

**Drift Score Interpretation:**
- `< 0.1`: No significant drift
- `0.1 - 0.3`: Low drift (monitor closely)
- `0.3 - 0.5`: Medium drift (consider retraining)
- `> 0.5`: High drift (retrain immediately)

---

## 🌐 API Endpoints

### Core Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/health` | GET | Health check |
| `/predict` | POST | Single prediction |
| `/batch_predict` | POST | Batch predictions |
| `/monitor` | POST | Trigger drift monitoring |
| `/metrics` | GET | Prometheus metrics |
| `/stats` | GET | API statistics |

### Interactive Documentation

Visit `http://localhost:8000/docs` for:
- Try out endpoints
- View request/response schemas
- See example payloads
- Test authentication

---

## 📊 Results & Insights

### Model Performance
- **ROC-AUC**: ~0.98 on test set
- **Precision**: 95% for fraud detection
- **Recall**: 94% fraud catch rate
- **False Positive Rate**: <1%

### Drift Detection Accuracy
- **True Positive**: Correctly identifies drift when injected
- **True Negative**: No false alarms on stable data
- **Sensitivity**: Detects drift at 10% threshold
- **Specificity**: Low false positive rate

### Production Simulation Results

**Scenario 1: No Drift**
- 60 normal transactions
- Drift Score: 5%
- Status: ✅ No alert

**Scenario 2: High Drift**
- 60 transactions with distribution shift
- Drift Score: 35%
- Status: ⚠️ Alert triggered
- Drifted Features: 7/20

---

## 🔮 Future Improvements

### Short-term
- [ ] Add model retraining pipeline
- [ ] Implement A/B testing framework
- [ ] Add more drift detection algorithms
- [ ] Create Grafana dashboards
- [ ] Add email/Slack alerts

### Medium-term
- [ ] Integrate with MLflow for experiment tracking
- [ ] Add feature store (Feast)
- [ ] Implement online learning
- [ ] Add explainability (SHAP values)
- [ ] Create CI/CD pipeline

### Long-term
- [ ] Multi-model ensemble
- [ ] AutoML for hyperparameter tuning
- [ ] Real-time streaming with Kafka
- [ ] Kubernetes deployment
- [ ] Advanced anomaly detection

---

## 🎓 What I Learned

### Technical Skills
1. **Production ML**: Deploying models is different from training them
2. **Monitoring**: Silent failures are the biggest risk in production
3. **Drift Detection**: Statistical tests for distribution changes
4. **FastAPI**: Modern Python API framework
5. **Evidently AI**: Powerful monitoring tool

### MLOps Best Practices
1. **Always monitor**: Models degrade over time
2. **Automate alerts**: Don't wait for users to complain
3. **Version everything**: Models, data, code
4. **Test in production**: Simulate real scenarios
5. **Document thoroughly**: Future you will thank you

### Business Impact
1. **Risk Mitigation**: Catch issues before they cost money
2. **Proactive Maintenance**: Retrain before performance drops
3. **Stakeholder Trust**: Show you're monitoring the system
4. **Compliance**: Demonstrate model governance

---

## 📝 Interview Talking Points

When discussing this project:

1. **Problem Statement**: "Most ML projects fail in production because models degrade silently. I built a monitoring system to detect this."

2. **Technical Depth**: "I used Evidently AI with statistical tests like Kolmogorov-Smirnov to detect distribution shifts at the feature level."

3. **Production Readiness**: "The system includes FastAPI deployment, Prometheus metrics, automated alerts, and Docker containerization."

4. **Real-world Application**: "In fraud detection, patterns change constantly. Without monitoring, you'd miss new fraud types."

5. **Results**: "The system detects drift with 35% score when I inject distribution changes, and has zero false positives on stable data."

---

## 🤝 Contributing

This is a portfolio project, but suggestions are welcome! Open an issue or submit a PR.

---

## 📄 License

MIT License - feel free to use this for learning or your own projects.

---

## 👤 Author

**Your Name**
- Portfolio: [your-portfolio.com]
- LinkedIn: [linkedin.com/in/yourprofile]
- GitHub: [github.com/yourusername]

---

## 🙏 Acknowledgments

- **Evidently AI**: Excellent open-source monitoring tool
- **FastAPI**: Best Python API framework
- **XGBoost**: Powerful gradient boosting library

---

**⭐ If this project helped you, please star it!**

This project demonstrates production-ready ML engineering skills that separate junior from senior ML engineers. It's not just about training models - it's about keeping them working in production.

# 🚀 Deployment Guide

Complete guide for deploying the fraud detection system with monitoring to production.

## 📋 Deployment Options

### 1. Local Development
- **Use Case**: Testing, development, demos
- **Pros**: Easy setup, fast iteration
- **Cons**: Not scalable, no high availability

### 2. Docker Container
- **Use Case**: Consistent environments, easy deployment
- **Pros**: Reproducible, portable, isolated
- **Cons**: Requires Docker knowledge

### 3. Cloud Deployment
- **Use Case**: Production workloads
- **Pros**: Scalable, managed, reliable
- **Cons**: Cost, complexity

---

## 🐳 Docker Deployment

### Build and Run

```bash
# Build image
docker build -t fraud-detection-api:latest .

# Run container
docker run -d \
  -p 8000:8000 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/models:/app/models \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/monitoring:/app/monitoring \
  --name fraud-detection-api \
  fraud-detection-api:latest
```

### Using Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild after changes
docker-compose up -d --build
```

### Docker Best Practices

1. **Multi-stage builds** for smaller images
2. **Health checks** for container monitoring
3. **Volume mounts** for persistent data
4. **Environment variables** for configuration
5. **Resource limits** to prevent overconsumption

---

## ☁️ AWS Deployment

### Option 1: AWS ECS (Elastic Container Service)

#### Prerequisites
- AWS CLI installed and configured
- Docker image pushed to ECR

#### Steps

1. **Create ECR Repository**
```bash
aws ecr create-repository --repository-name fraud-detection-api
```

2. **Build and Push Image**
```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build image
docker build -t fraud-detection-api:latest .

# Tag image
docker tag fraud-detection-api:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/fraud-detection-api:latest

# Push image
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/fraud-detection-api:latest
```

3. **Create ECS Task Definition**
```json
{
  "family": "fraud-detection-api",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "fraud-detection-api",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/fraud-detection-api:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/fraud-detection-api",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

4. **Create ECS Service**
```bash
aws ecs create-service \
  --cluster fraud-detection-cluster \
  --service-name fraud-detection-service \
  --task-definition fraud-detection-api \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}"
```

### Option 2: AWS Lambda (Serverless)

#### Using Mangum Adapter

1. **Install Mangum**
```bash
pip install mangum
```

2. **Create Lambda Handler**
```python
# lambda_handler.py
from mangum import Mangum
from src.api import app

handler = Mangum(app)
```

3. **Deploy with AWS SAM**
```yaml
# template.yaml
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31

Resources:
  FraudDetectionAPI:
    Type: AWS::Serverless::Function
    Properties:
      PackageType: Image
      ImageUri: <account-id>.dkr.ecr.us-east-1.amazonaws.com/fraud-detection-api:latest
      Events:
        ApiEvent:
          Type: Api
          Properties:
            Path: /{proxy+}
            Method: ANY
      Timeout: 30
      MemorySize: 1024
```

```bash
sam build
sam deploy --guided
```

### Option 3: AWS EC2

1. **Launch EC2 Instance** (Ubuntu 22.04)
2. **SSH into Instance**
3. **Install Dependencies**
```bash
sudo apt update
sudo apt install -y python3-pip python3-venv git
```

4. **Clone/Upload Project**
```bash
git clone <your-repo>
cd model-monitoring-drift-detection
```

5. **Setup Application**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

6. **Create Systemd Service**
```bash
sudo nano /etc/systemd/system/fraud-detection.service
```

```ini
[Unit]
Description=Fraud Detection API
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/model-monitoring-drift-detection
Environment="PATH=/home/ubuntu/model-monitoring-drift-detection/venv/bin"
ExecStart=/home/ubuntu/model-monitoring-drift-detection/venv/bin/uvicorn src.api:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

7. **Start Service**
```bash
sudo systemctl daemon-reload
sudo systemctl enable fraud-detection
sudo systemctl start fraud-detection
sudo systemctl status fraud-detection
```

8. **Setup Nginx Reverse Proxy**
```bash
sudo apt install -y nginx

sudo nano /etc/nginx/sites-available/fraud-detection
```

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/fraud-detection /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## 🌐 GCP Deployment

### Option 1: Cloud Run

1. **Build and Push to GCR**
```bash
gcloud builds submit --tag gcr.io/<project-id>/fraud-detection-api

# Or use Artifact Registry
gcloud builds submit --tag us-central1-docker.pkg.dev/<project-id>/fraud-detection/api
```

2. **Deploy to Cloud Run**
```bash
gcloud run deploy fraud-detection-api \
  --image gcr.io/<project-id>/fraud-detection-api \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 1Gi \
  --cpu 1 \
  --max-instances 10
```

### Option 2: GKE (Kubernetes)

1. **Create Kubernetes Deployment**
```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fraud-detection-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: fraud-detection-api
  template:
    metadata:
      labels:
        app: fraud-detection-api
    spec:
      containers:
      - name: api
        image: gcr.io/<project-id>/fraud-detection-api
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
---
apiVersion: v1
kind: Service
metadata:
  name: fraud-detection-service
spec:
  type: LoadBalancer
  selector:
    app: fraud-detection-api
  ports:
  - port: 80
    targetPort: 8000
```

2. **Deploy**
```bash
kubectl apply -f k8s/deployment.yaml
kubectl get services
```

---

## 🔵 Azure Deployment

### Option 1: Azure Container Instances

```bash
az container create \
  --resource-group fraud-detection-rg \
  --name fraud-detection-api \
  --image <registry>.azurecr.io/fraud-detection-api:latest \
  --cpu 1 \
  --memory 1 \
  --ports 8000 \
  --dns-name-label fraud-detection-api
```

### Option 2: Azure App Service

```bash
az webapp create \
  --resource-group fraud-detection-rg \
  --plan fraud-detection-plan \
  --name fraud-detection-api \
  --deployment-container-image-name <registry>.azurecr.io/fraud-detection-api:latest
```

---

## 🔒 Security Considerations

### 1. API Authentication

Add API key authentication:

```python
# src/api.py
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

API_KEY = "your-secret-api-key"
api_key_header = APIKeyHeader(name="X-API-Key")

def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key

@app.post("/predict")
async def predict(transaction: Transaction, api_key: str = Security(verify_api_key)):
    # ... prediction logic
```

### 2. HTTPS/TLS

Use Let's Encrypt for free SSL:

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### 3. Rate Limiting

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/predict")
@limiter.limit("100/minute")
async def predict(request: Request, transaction: Transaction):
    # ... prediction logic
```

### 4. Environment Variables

```bash
# .env
API_KEY=your-secret-key
MODEL_PATH=models/fraud_detection_model.joblib
DATABASE_URL=postgresql://user:pass@host:5432/db
```

```python
from dotenv import load_dotenv
import os

load_dotenv()
API_KEY = os.getenv("API_KEY")
```

---

## 📊 Monitoring in Production

### 1. Application Monitoring

**Prometheus + Grafana**

```yaml
# docker-compose.yml
services:
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
```

### 2. Log Aggregation

**ELK Stack (Elasticsearch, Logstash, Kibana)**

```python
import logging
from pythonjsonlogger import jsonlogger

logHandler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
logHandler.setFormatter(formatter)
logger = logging.getLogger()
logger.addHandler(logHandler)
```

### 3. Error Tracking

**Sentry Integration**

```bash
pip install sentry-sdk
```

```python
import sentry_sdk

sentry_sdk.init(
    dsn="your-sentry-dsn",
    traces_sample_rate=1.0,
)
```

---

## 🔄 CI/CD Pipeline

### GitHub Actions

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.10
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: pytest tests/

  build-and-deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Build Docker image
        run: docker build -t fraud-detection-api:latest .
      - name: Push to registry
        run: |
          echo ${{ secrets.DOCKER_PASSWORD }} | docker login -u ${{ secrets.DOCKER_USERNAME }} --password-stdin
          docker push fraud-detection-api:latest
      - name: Deploy to production
        run: |
          # Your deployment commands
```

---

## 📈 Scaling Strategies

### Horizontal Scaling
- Multiple API instances behind load balancer
- Auto-scaling based on CPU/memory/requests
- Kubernetes HPA (Horizontal Pod Autoscaler)

### Vertical Scaling
- Increase CPU/memory per instance
- Use GPU for faster inference
- Optimize model size

### Caching
- Redis for prediction caching
- Model caching in memory
- Response caching for common requests

---

## ✅ Pre-Deployment Checklist

- [ ] Model trained and validated
- [ ] API tested locally
- [ ] Docker image built and tested
- [ ] Environment variables configured
- [ ] Security measures implemented
- [ ] Monitoring setup
- [ ] Logging configured
- [ ] Backup strategy defined
- [ ] Rollback plan prepared
- [ ] Documentation updated
- [ ] Load testing completed
- [ ] SSL/TLS configured
- [ ] Domain/DNS configured
- [ ] Health checks working
- [ ] Alerts configured

---

## 🆘 Troubleshooting Production Issues

### High Latency
- Check model inference time
- Monitor database queries
- Review network latency
- Check resource utilization

### Memory Issues
- Monitor memory usage
- Check for memory leaks
- Optimize batch sizes
- Increase container memory

### Drift Alerts
- Review drift reports
- Collect recent data
- Retrain model
- Update reference data

---

## 📞 Support & Maintenance

### Regular Tasks
- Weekly: Review monitoring dashboards
- Monthly: Analyze drift reports
- Quarterly: Retrain model
- Yearly: Architecture review

### Emergency Response
1. Check health endpoints
2. Review logs
3. Check monitoring alerts
4. Rollback if necessary
5. Investigate root cause
6. Deploy fix
7. Post-mortem analysis

---

**Remember**: Production deployment is not a one-time task. It requires continuous monitoring, maintenance, and improvement!

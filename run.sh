#!/bin/bash

# Fraud Detection System - Quick Start Script

set -e

echo "=========================================="
echo "Fraud Detection System - Quick Start"
echo "=========================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Create necessary directories
echo "Creating directories..."
mkdir -p data/raw data/processed models logs monitoring/reports

# Generate data
echo ""
echo "Step 1: Generating training data..."
python src/data_generator.py

# Train model
echo ""
echo "Step 2: Training model..."
python src/train.py

# Start API
echo ""
echo "Step 3: Starting API server..."
echo "API will be available at http://localhost:8000"
echo "API documentation at http://localhost:8000/docs"
echo ""
echo "To test the system, run in another terminal:"
echo "  python src/simulate_production.py"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python src/api.py

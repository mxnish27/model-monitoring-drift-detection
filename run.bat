@echo off
REM Fraud Detection System - Quick Start Script for Windows

echo ==========================================
echo Fraud Detection System - Quick Start
echo ==========================================

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -q --upgrade pip
pip install -q -r requirements.txt

REM Create necessary directories
echo Creating directories...
if not exist "data\raw" mkdir data\raw
if not exist "data\processed" mkdir data\processed
if not exist "models" mkdir models
if not exist "logs" mkdir logs
if not exist "monitoring\reports" mkdir monitoring\reports

REM Generate data
echo.
echo Step 1: Generating training data...
python src\data_generator.py

REM Train model
echo.
echo Step 2: Training model...
python src\train.py

REM Start API
echo.
echo Step 3: Starting API server...
echo API will be available at http://localhost:8000
echo API documentation at http://localhost:8000/docs
echo.
echo To test the system, run in another terminal:
echo   python src\simulate_production.py
echo.
echo Press Ctrl+C to stop the server
echo.

python src\api.py

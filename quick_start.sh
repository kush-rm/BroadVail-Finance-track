#!/bin/bash

echo "=========================================="
echo "BroadVail Finance Track - Quick Start"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "Installing requirements..."
pip install -r requirements.txt

# Train models
echo ""
echo "Training models..."
python train_models.py

# Generate predictions
echo ""
echo "Generating predictions..."
python predict.py

# Start Streamlit app
echo ""
echo "Starting Streamlit dashboard..."
echo "Open http://localhost:8501 in your browser"
streamlit run app.py


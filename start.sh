#!/bin/bash

echo "=========================================="
echo "BroadVail Finance Track - Startup"
echo "=========================================="
echo ""

# Check if models exist
if [ ! -f "models/xgb_model.pkl" ]; then
    echo "⚠️  Models not found. Training models first..."
    echo "This will take 5-15 minutes..."
    python train_models.py
    echo ""
fi

# Check Python dependencies
echo "Checking Python dependencies..."
python3 -c "import flask" 2>/dev/null || {
    echo "Installing Python dependencies..."
    pip install -r requirements.txt
}

# Check Node dependencies
echo "Checking Node dependencies..."
if [ ! -d "frontend/node_modules" ]; then
    echo "Installing Node dependencies..."
    cd frontend
    npm install
    cd ..
fi

echo ""
echo "=========================================="
echo "Starting servers..."
echo "=========================================="
echo ""
echo "Backend will start on: http://localhost:5000"
echo "Frontend will start on: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Start backend in background
cd backend
python app.py &
BACKEND_PID=$!
cd ..

# Wait a moment for backend to start
sleep 3

# Start frontend
cd frontend
npm start &
FRONTEND_PID=$!
cd ..

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Stopping servers..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    exit
}

trap cleanup SIGINT SIGTERM

# Wait for processes
wait


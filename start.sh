#!/bin/bash
# OperatorWeb - One-Command Startup Script

echo "================================"
echo "Starting OperatorWeb"
echo "================================"

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Stopping servers..."
    kill $(jobs -p) 2>/dev/null
    echo "Servers stopped."
    exit 0
}

trap cleanup SIGINT SIGTERM

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "ERROR: Virtual environment not found. Run ./scripts/setup.sh first."
    exit 1
fi

# Check if frontend exists
if [ ! -d "frontend/node_modules" ]; then
    echo "ERROR: Frontend dependencies not installed."
    echo "Run: cd frontend && npm install"
    exit 1
fi

# Start Backend
echo ""
echo "Starting Backend API..."
source venv/bin/activate
python src/backend/app.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Start Frontend
echo ""
echo "Starting Frontend..."
cd frontend
npm run dev &
FRONTEND_PID=$!

# Wait a bit for frontend to start
sleep 3

echo ""
echo "================================"
echo "✓ OperatorWeb is running!"
echo "================================"
echo ""
echo "Frontend: http://localhost:5173"
echo "Backend:  http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop both servers"
echo "================================"

# Wait for user to stop
wait

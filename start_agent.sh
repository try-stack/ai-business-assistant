#!/bin/bash

echo "Starting AI Customer Service Agent..."
echo

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
else
    source .venv/bin/activate
fi

echo "[1/3] Starting FastAPI Backend..."
python -m src.main &
BACKEND_PID=$!

sleep 3

echo "[2/3] Starting Streamlit Chat Interface..."
streamlit run src/ui/app.py --server.port 8501 &
CHAT_PID=$!

sleep 2

echo "[3/3] Starting Package Manager..."
streamlit run src/ui/package_manager.py --server.port 8502 &
PACKAGE_PID=$!

echo
echo "========================================"
echo "   AI Customer Service Agent Started!"
echo "========================================"
echo
echo "Services:"
echo " - FastAPI Backend:     http://localhost:8000"
echo " - Chat Interface:      http://localhost:8501"  
echo " - Package Manager:     http://localhost:8502"
echo " - API Documentation:   http://localhost:8000/docs"
echo
echo "Process IDs: Backend=$BACKEND_PID, Chat=$CHAT_PID, Package=$PACKAGE_PID"
echo
echo "Press Ctrl+C to stop all services..."

# Wait for Ctrl+C
trap 'echo "Stopping services..."; kill $BACKEND_PID $CHAT_PID $PACKAGE_PID; exit' INT
wait
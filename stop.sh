#!/bin/bash
# OperatorWeb - Stop All Servers

echo "Stopping OperatorWeb servers..."

# Kill frontend (port 5173)
lsof -ti:5173 | xargs kill -9 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✓ Frontend stopped (port 5173)"
else
    echo "○ Frontend was not running"
fi

# Kill backend (port 5000)
lsof -ti:5000 | xargs kill -9 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✓ Backend stopped (port 5000)"
else
    echo "○ Backend was not running"
fi

echo ""
echo "All servers stopped."

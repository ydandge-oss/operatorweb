#!/bin/bash
# OperatorWeb - Run Development Server

set -e

echo "Starting OperatorWeb development server..."

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "ERROR: Virtual environment not found. Run ./scripts/setup.sh first."
    exit 1
fi

# Check if Flask app exists
if [ -f "src/backend/app.py" ]; then
    echo "Starting Flask server..."
    export FLASK_APP=src/backend/app.py
    export FLASK_ENV=development
    flask run --host=0.0.0.0 --port=5000
else
    echo "Flask app not yet implemented (src/backend/app.py)"
    echo "This will be created in Week 4 (Phase 2)"
    echo ""
    echo "For now, you can test the CLI:"
    echo "  python src/backend/main.py --help"
fi

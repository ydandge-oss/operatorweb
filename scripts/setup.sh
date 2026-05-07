#!/bin/bash
# OperatorWeb - Development Environment Setup

set -e

echo "================================"
echo "OperatorWeb Setup"
echo "================================"

# Check Python version
echo "Checking Python version..."
python3 --version

if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 not found. Please install Python 3.9 or higher."
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Skipping creation."
else
    python3 -m venv venv
    echo "Virtual environment created."
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Install development dependencies
echo ""
echo "Installing development dependencies..."
pip install -e ".[dev]"

# Create data directories
echo ""
echo "Creating data directories..."
mkdir -p data/reference-data
mkdir -p data/test-data

# Setup complete
echo ""
echo "================================"
echo "Setup Complete!"
echo "================================"
echo ""
echo "To activate the virtual environment, run:"
echo "  source venv/bin/activate"
echo ""
echo "To test the CLI, run:"
echo "  python src/backend/main.py --help"
echo ""
echo "To start development:"
echo "  1. Review DEVELOPMENT_PLAN.md"
echo "  2. Start with Week 1, Day 1-2 tasks"
echo "  3. Commit changes regularly to git"
echo ""

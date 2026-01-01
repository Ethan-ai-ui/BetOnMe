#!/bin/bash
# BetOnMe - Quick Start Script for Linux/Mac

echo ""
echo "========================================"
echo "  BetOnMe - Premier League Predictions"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi

# Activate venv
echo "Activating virtual environment..."
source venv/bin/activate

# Install/upgrade requirements
echo "Installing dependencies..."
pip install -r requirements.txt > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi
echo "✓ Dependencies installed"

# Initialize database
echo "Initializing database..."
python -c "from src.database.models import init_db; init_db()" > /dev/null 2>&1
echo "✓ Database initialized"

# Copy .env if not exists
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "✓ Created .env file (edit with your API keys)"
    fi
fi

# Start the server
echo ""
echo "========================================"
echo "  Starting BetOnMe Server"
echo "========================================"
echo ""
echo "🚀 Server starting on http://localhost:5000"
echo ""
echo "📖 Press Ctrl+C to stop the server"
echo ""

python main.py

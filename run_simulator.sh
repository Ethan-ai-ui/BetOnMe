#!/bin/bash
# BetOnMe Betting Simulator - Quick Start Script for Mac/Linux

echo ""
echo "========================================"
echo "  🎰 BetOnMe Betting Simulator"
echo "========================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 not found"
    echo "Please install Python 3.8+"
    exit 1
fi

# Create venv
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
echo "Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "Installing dependencies..."
pip install flask flask-cors flask-restx -q

echo ""
echo "========================================"
echo "  Starting Betting Simulator"
echo "========================================"
echo ""
echo "✅ Dummy Money: Each user gets \$10,000 to bet"
echo "✅ Real Odds: Betting on Premier League matches"
echo "✅ Recharge: Get more money when you run out"
echo ""
echo "🌐 Open http://localhost:5000 in your browser"
echo "Press Ctrl+C to stop"
echo ""

python app_simulator.py

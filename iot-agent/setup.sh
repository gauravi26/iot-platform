#!/bin/bash

# ============================================================
# IoT Agent Setup Script
# ============================================================

echo "=================================================="
echo "  IoT Remote Execution Agent - Setup"
echo "=================================================="
echo ""

# Check Python
echo "1️⃣  Checking Python..."
python3 --version || { echo "❌ Python3 not found"; exit 1; }
echo "✓ Python3 found"
echo ""

# Create virtual environment
echo "2️⃣  Creating virtual environment..."
python3 -m venv venv || { echo "❌ Failed"; exit 1; }
echo "✓ Virtual environment created"
echo ""

# Activate virtual environment
echo "3️⃣  Activating virtual environment..."
source venv/bin/activate
echo "✓ Activated"
echo ""

# Install dependencies
echo "4️⃣  Installing dependencies..."
pip install --upgrade pip > /dev/null
pip install -r requirements.txt || { echo "❌ Failed"; exit 1; }
echo "✓ Dependencies installed"
echo ""

# Create logs directory
echo "5️⃣  Creating logs directory..."
mkdir -p logs
echo "✓ Created"
echo ""

echo "=================================================="
echo "  ✅ Setup Complete!"
echo "=================================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Activate venv:  source venv/bin/activate"
echo "2. Run agent:      python3 agent.py"
echo ""
#!/bin/bash

# TradeSage Local Setup Script

echo "💹 Setting up TradeSage for local development..."

# 1. Create .env from .env.example if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env from .env.example..."
    cp .env.example .env
    echo "⚠️  Please update the .env file with your actual API keys and configuration."
else
    echo "✅ .env file already exists."
fi

# 2. Check for Python
if ! command -v python3 &> /dev/null; then
    echo "❌ python3 could not be found. Please install Python 3.9+."
    exit 1
fi

# 3. Create virtual environment (optional but recommended)
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

echo "🚀 To start the backend:"
echo "   source venv/bin/activate (if using venv)"
echo "   pip install -r requirements.txt"
echo "   python3 start_backend.py"

echo ""
echo "📱 To start the frontend (requires Node.js):"
echo "   cd frontend"
echo "   npm install"
echo "   npm start"

echo ""
echo "✅ Setup script completed!"

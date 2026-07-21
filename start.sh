#!/bin/bash
set -e

echo "🚀 CodeLens Quick Start"
echo "======================="

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Setup backend
echo ""
echo "📦 Setting up backend..."
cd backend

# Create virtual environment if not exists
if [ ! -d ".venv" ]; then
    echo "  → Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Install dependencies
echo "  → Installing Python dependencies..."
pip install -q -e ".."

# Create .env if not exists
if [ ! -f ".env" ]; then
    echo "  → Creating .env file..."
    cp .env.example .env
    echo "  ⚠️  IMPORTANT: Edit backend/.env and add your OPENAI_API_KEY"
fi

# Create uploads directory
mkdir -p uploads

echo ""
echo "✅ Backend ready!"
echo ""
echo "📝 To start the backend server, run:"
echo "   cd backend && source .venv/bin/activate && uvicorn app.main:app --reload --port 8000"
echo ""
echo "🌐 API docs will be at: http://localhost:8000/docs"
echo ""
echo "📦 To setup frontend (in a new terminal):"
echo "   cd frontend && npm install && npm run dev"
echo ""
echo "⚠️  NOTE: If you want AI features to work, set OPENAI_API_KEY in backend/.env"

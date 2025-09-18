#!/bin/bash

# Multi-Agent AI Collaboration Platform - Backend Startup Script

echo "🚀 Starting AI Collaboration Platform Backend..."

# Check if virtual environment exists
if [ ! -d "backend/venv" ]; then
    echo "📦 Creating Python virtual environment..."
    cd backend
    python3 -m venv venv
    cd ..
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source backend/venv/bin/activate

# Install dependencies
echo "📚 Installing Python dependencies..."
cd backend
pip install -r requirements.txt

# Copy environment file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "⚙️ Creating environment file..."
    cp .env.example .env
    echo "⚠️  Please edit backend/.env with your API keys before running the server"
    echo "   - Add your OPENROUTER_API_KEY"
    echo "   - Add your LANGSMITH_API_KEY (optional)"
    echo "   - Update SECRET_KEY for production"
fi

# Create database directory
mkdir -p database

echo "✅ Backend setup complete!"
echo "🚀 Starting the development server..."

# Start the server with virtual environment activated
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
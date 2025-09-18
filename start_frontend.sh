#!/bin/bash

# Multi-Agent AI Collaboration Platform - Frontend Startup Script

echo "🚀 Starting AI Collaboration Platform Frontend..."

# Check if node_modules exists
if [ ! -d "frontend/node_modules" ]; then
    echo "📦 Installing Node.js dependencies..."
    cd frontend
    npm install
    cd ..
fi

echo "✅ Frontend setup complete!"
echo "📖 To start the development server:"
echo "   cd frontend"
echo "   npm run dev"
echo ""
echo "🌐 Frontend will be available at: http://localhost:3000"
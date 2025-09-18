#!/bin/bash

# Multi-Agent AI Collaboration Platform - Complete Setup Script

echo "🎯 Setting up AI Collaboration Platform..."
echo "========================================"

# Make scripts executable
chmod +x start_backend.sh
chmod +x start_frontend.sh

# Setup backend
echo "🔧 Setting up backend..."
./start_backend.sh

echo ""
echo "🎨 Setting up frontend..."
./start_frontend.sh

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 Quick Start Instructions:"
echo "============================"
echo ""
echo "1. Configure API Keys:"
echo "   Edit backend/.env and add your API keys:"
echo "   - OPENROUTER_API_KEY=your_key_here"
echo "   - LANGSMITH_API_KEY=your_key_here (optional)"
echo ""
echo "2. Start Backend (Terminal 1):"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   uvicorn app.main:app --reload"
echo ""
echo "3. Start Frontend (Terminal 2):"
echo "   cd frontend"
echo "   npm run dev"
echo ""
echo "4. Open your browser:"
echo "   Frontend: http://localhost:3000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "🔗 Links:"
echo "   - GitHub: Your repository"
echo "   - Documentation: ./docs/"
echo "   - OpenRouter: https://openrouter.ai/"
echo "   - LangSmith: https://smith.langchain.com/"
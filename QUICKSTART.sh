#!/bin/bash

echo "🚀 Marketing SaaS Platform - Quick Start Script"
echo "================================================"
echo ""

# Check if we're in the right directory
if [ ! -f "docker-compose.yml" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    exit 1
fi

# Check for .env file
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  IMPORTANT: Please edit .env and add your CLAUDE_API_KEY"
    echo "   Get your key from: https://console.anthropic.com/"
    echo ""
    read -p "Press Enter after adding your API key to .env..."
fi

echo "1️⃣  Starting Backend Services (PostgreSQL + Redis + FastAPI)..."
echo "   This may take 30-60 seconds on first run..."
docker compose up -d

if [ $? -ne 0 ]; then
    echo "❌ Error: Docker Compose failed. Make sure Docker is installed and running."
    echo "   Install Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check backend health
echo "🔍 Checking backend health..."
curl -s http://localhost:8000/health > /dev/null
if [ $? -eq 0 ]; then
    echo "✅ Backend is running at http://localhost:8000"
    echo "   API Docs: http://localhost:8000/docs"
else
    echo "⚠️  Backend starting... (check logs: docker compose logs backend)"
fi

echo ""
echo "2️⃣  Starting Frontend (Next.js)..."
cd frontend

if [ ! -d "node_modules" ]; then
    echo "📦 Installing frontend dependencies..."
    npm install
fi

echo "🎨 Starting development server..."
echo ""
echo "================================================"
echo "🎉 Platform is ready!"
echo "================================================"
echo ""
echo "Frontend: http://localhost:3000"
echo "Backend:  http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Next steps:"
echo "1. Open http://localhost:3000 in your browser"
echo "2. Go to Dashboard → Upload Data"
echo "3. Upload sample files from data/samples/"
echo ""
echo "Starting frontend now..."
echo ""

npm run dev

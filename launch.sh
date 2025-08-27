#!/bin/bash

echo "🚀 Launching JobSwipe AI - TikTok for Job Discovery"
echo "=================================================="

# Check if we're in the right directory
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo "❌ Error: Please run this script from the jobswipe-ai root directory"
    exit 1
fi

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "🔍 Checking prerequisites..."

if ! command_exists python3; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

if ! command_exists node; then
    echo "❌ Node.js is required but not installed"
    exit 1
fi

if ! command_exists npm; then
    echo "❌ npm is required but not installed"
    exit 1
fi

echo "✅ Prerequisites check passed"

# Setup backend
echo "🐍 Setting up backend..."
cd backend

if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found. Please add your API keys:"
    echo "   OPENAI_API_KEY=your_key_here"
    echo "   ANTHROPIC_API_KEY=your_key_here"
    echo "   THEIRSTACK_API_KEY=your_key_here"
fi

echo "📦 Installing Python dependencies..."
pip3 install -r requirements.txt

echo "🗄️  Initializing database..."
python3 -c "from main import init_db; init_db()"

# Start backend in background
echo "🔥 Starting backend server..."
python3 main.py &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Setup frontend
echo "⚛️  Setting up frontend..."
cd ../frontend

echo "📦 Installing Node dependencies..."
npm install

# Start frontend
echo "🎨 Starting frontend development server..."
npm run dev &
FRONTEND_PID=$!

# Wait for servers to start
sleep 5

echo ""
echo "🎉 JobSwipe AI is now running!"
echo "================================"
echo "📱 Frontend: http://localhost:3000"
echo "🔗 Backend API: http://localhost:8000"
echo "📖 API Docs: http://localhost:8000/docs"
echo ""
echo "🎯 Quick Start:"
echo "1. Open http://localhost:3000 in your browser"
echo "2. Click the + button to add a job URL"
echo "3. Paste a LinkedIn, Indeed, or Handshake job URL"
echo "4. Start swiping! (← dismiss, → shortlist, ↑ apply)"
echo ""
echo "⚠️  Note: You'll need to add API keys to backend/.env for full functionality"
echo ""
echo "To stop the servers:"
echo "kill $BACKEND_PID $FRONTEND_PID"

# Keep script running
wait
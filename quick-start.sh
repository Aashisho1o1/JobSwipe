#!/bin/bash

# JobSwipe AI - Quick Start Script
# Simplified setup for n8n version

echo "🚀 JobSwipe AI - Quick Start Setup"
echo "=================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+"
    exit 1
fi

echo "✅ Python $(python3 --version) found"
echo ""

# Navigate to backend
cd backend || exit 1

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check for .env file
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env file with your credentials:"
    echo "   - DATABASE_URL"
    echo "   - OPENAI_API_KEY"
    echo "   - N8N_WEBHOOK_URL (optional but recommended)"
    echo ""
    read -p "Press Enter after editing .env file..."
fi

# Check if DATABASE_URL is set
source .env
if [ -z "$DATABASE_URL" ]; then
    echo ""
    echo "⚠️  WARNING: DATABASE_URL not set in .env"
    echo "Please set it before starting the server"
    echo ""
fi

# Initialize database
echo "🗄️  Initializing database..."
python init_db.py

echo ""
echo "✅ Setup complete!"
echo ""
echo "🎯 Next steps:"
echo "   1. Start the API server:"
echo "      cd backend"
echo "      source venv/bin/activate  # or venv\\Scripts\\activate on Windows"
echo "      uvicorn simple_main:app --reload --port 8000"
echo ""
echo "   2. Setup n8n automation (optional but recommended):"
echo "      - Read: ../N8N_SETUP_GUIDE.md"
echo "      - Import: ../n8n-workflow-template.json"
echo ""
echo "   3. Test the API:"
echo "      curl http://localhost:8000/health"
echo ""
echo "   4. Process your first job:"
echo "      curl -X POST http://localhost:8000/jobs/process-url \\"
echo "        -H 'Content-Type: application/json' \\"
echo "        -d '{\"url\": \"https://www.linkedin.com/jobs/view/123456\", \"use_automation\": false}'"
echo ""
echo "💰 Don't forget to setup n8n to save $240-$3,600/year vs Zapier!"
echo ""
echo "📚 Documentation:"
echo "   - API Docs: http://localhost:8000/docs"
echo "   - Setup Guide: ../N8N_SETUP_GUIDE.md"
echo "   - Migration: ../MIGRATION_GUIDE.md"
echo ""
echo "Happy job hunting! 🎉"

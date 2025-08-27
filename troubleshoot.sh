#!/bin/bash

echo "🔍 JobSwipe AI Deployment Troubleshooter"
echo "========================================"

# Check if we're in the right directory
if [ ! -f "README.md" ] || [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo "❌ Please run this from the jobswipe-ai root directory"
    exit 1
fi

echo ""
echo "📋 System Check"
echo "---------------"

# Check Node.js
if command -v node &> /dev/null; then
    echo "✅ Node.js: $(node --version)"
else
    echo "❌ Node.js not installed"
fi

# Check Python
if command -v python3 &> /dev/null; then
    echo "✅ Python: $(python3 --version)"
else
    echo "❌ Python3 not installed"
fi

# Check Railway CLI
if command -v railway &> /dev/null; then
    echo "✅ Railway CLI: $(railway --version)"
else
    echo "❌ Railway CLI not installed - run: npm install -g @railway/cli"
fi

# Check Vercel CLI  
if command -v vercel &> /dev/null; then
    echo "✅ Vercel CLI: $(vercel --version)"
else
    echo "❌ Vercel CLI not installed - run: npm install -g vercel"
fi

echo ""
echo "🔧 Backend Check"
echo "---------------"

cd backend

# Check Python dependencies
echo "Checking Python dependencies..."
python3 -c "
import sys
missing = []
try:
    import fastapi, uvicorn, asyncpg, requests, openai
    from bs4 import BeautifulSoup
    print('✅ Core dependencies installed')
except ImportError as e:
    print(f'❌ Missing dependencies: {e}')
"

# Check if .env exists
if [ -f ".env" ]; then
    echo "✅ .env file exists"
    if grep -q "OPENAI_API_KEY=your_" .env 2>/dev/null; then
        echo "⚠️  Warning: Please update OPENAI_API_KEY in .env"
    else
        echo "✅ OPENAI_API_KEY appears to be set"
    fi
else
    echo "⚠️  .env file not found - copy from .env.example"
fi

# Check if Railway is configured
if railway status &> /dev/null; then
    echo "✅ Railway project linked"
    echo "📊 Railway status:"
    railway status
else
    echo "⚠️  No Railway project linked - run: railway new"
fi

cd ..

echo ""
echo "🎨 Frontend Check"
echo "----------------"

cd frontend

# Check if node_modules exists
if [ -d "node_modules" ]; then
    echo "✅ Node modules installed"
else
    echo "⚠️  Node modules not installed - run: npm install"
fi

# Test build
echo "Testing frontend build..."
if npm run build &> /dev/null; then
    echo "✅ Frontend builds successfully"
else
    echo "❌ Frontend build failed - check: npm run build"
fi

# Check Vercel configuration
if [ -f ".vercel/project.json" ]; then
    echo "✅ Vercel project configured"
else
    echo "⚠️  No Vercel project linked - run: vercel"
fi

cd ..

echo ""
echo "🌐 Network Connectivity"
echo "-----------------------"

# Test internet connection
if curl -s --head https://api.openai.com > /dev/null; then
    echo "✅ Can reach OpenAI API"
else
    echo "❌ Cannot reach OpenAI API - check internet connection"
fi

if curl -s --head https://railway.app > /dev/null; then
    echo "✅ Can reach Railway"
else
    echo "❌ Cannot reach Railway - check internet connection"
fi

if curl -s --head https://vercel.com > /dev/null; then
    echo "✅ Can reach Vercel"
else
    echo "❌ Cannot reach Vercel - check internet connection"
fi

echo ""
echo "📝 Quick Fixes"
echo "--------------"
echo "🔧 Backend issues:"
echo "   - Missing deps: cd backend && pip install -r requirements.txt"
echo "   - Database: railway run python init_db.py"
echo "   - Logs: railway logs"

echo ""
echo "🔧 Frontend issues:"
echo "   - Build fails: npm run build (check for TypeScript errors)"
echo "   - API errors: Check NEXT_PUBLIC_API_URL in environment"
echo "   - CORS errors: Update ALLOWED_ORIGINS in Railway"

echo ""
echo "🔧 Environment variables:"
echo "   - Backend: railway variables"
echo "   - Frontend: vercel env ls"

echo ""
echo "🆘 Still stuck? Check:"
echo "   📖 DEPLOYMENT_GUIDE.md"
echo "   📖 Railway docs: https://docs.railway.app"
echo "   📖 Vercel docs: https://vercel.com/docs"
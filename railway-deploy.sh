#!/bin/bash

echo "🚀 Deploying JobSwipe AI to Railway & Vercel"
echo "============================================="

# Check if railway CLI is installed
if ! command -v railway &> /dev/null; then
    echo "❌ Railway CLI is not installed. Install it first:"
    echo "   npm install -g @railway/cli"
    echo "   Or visit: https://railway.app/cli"
    exit 1
fi

# Check if vercel CLI is installed  
if ! command -v vercel &> /dev/null; then
    echo "❌ Vercel CLI is not installed. Install it first:"
    echo "   npm install -g vercel"
    exit 1
fi

echo "✅ CLI tools available"

# Deploy to Railway (Backend + Database)
echo ""
echo "🔧 Setting up Railway backend deployment..."
echo "1. Create a new Railway project"
echo "2. Add PostgreSQL service"
echo "3. Deploy backend"

cd backend

echo ""
echo "📝 Railway deployment steps:"
echo "   1. Run: railway login"
echo "   2. Run: railway new (create new project)"
echo "   3. Run: railway add -s postgresql (add database)"
echo "   4. Run: railway up (deploy backend)"
echo "   5. Copy the backend URL for Vercel setup"

echo ""
echo "🌍 Required Railway Environment Variables:"
echo "   OPENAI_API_KEY=your_openai_key"
echo "   ANTHROPIC_API_KEY=your_anthropic_key (optional)"
echo "   ALLOWED_ORIGINS=https://your-vercel-app.vercel.app,http://localhost:3000"

cd ..

# Deploy to Vercel (Frontend)
echo ""
echo "🎨 Setting up Vercel frontend deployment..."
echo "   1. Run: vercel login"
echo "   2. Run: vercel --cwd frontend (deploy frontend)"
echo "   3. Set environment variable: NEXT_PUBLIC_API_URL=https://your-railway-app.railway.app"

echo ""
echo "📋 Deployment Checklist:"
echo "✅ Backend files: railway.toml, Procfile, .env.example"
echo "✅ Frontend files: vercel.json, environment config"
echo "✅ CORS configured for production URLs"
echo "✅ Database initialization script ready"

echo ""
echo "🔗 Useful commands:"
echo "Railway:"
echo "  railway login                 - Login to Railway"
echo "  railway new                   - Create new project" 
echo "  railway add -s postgresql     - Add database"
echo "  railway up                    - Deploy backend"
echo "  railway logs                  - View logs"
echo "  railway variables             - Manage env vars"

echo ""
echo "Vercel:"
echo "  vercel login                  - Login to Vercel"
echo "  vercel --cwd frontend         - Deploy frontend"
echo "  vercel env add                - Add environment variables"

echo ""
echo "🎯 After deployment:"
echo "1. Get Railway backend URL"
echo "2. Update Vercel environment: NEXT_PUBLIC_API_URL" 
echo "3. Update Railway CORS: ALLOWED_ORIGINS"
echo "4. Test the application end-to-end"

echo ""
echo "🆘 Need help? Check:"
echo "   📖 Railway docs: https://docs.railway.app"
echo "   📖 Vercel docs: https://vercel.com/docs"
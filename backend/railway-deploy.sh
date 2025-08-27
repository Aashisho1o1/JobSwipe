#!/bin/bash
set -e

echo "🚀 Railway Deployment Script"
echo "=============================="

# Check if we're authenticated
echo "Checking Railway authentication..."
if ! railway whoami > /dev/null 2>&1; then
    echo "❌ Not authenticated with Railway"
    echo "Please run: railway login"
    exit 1
fi

echo "✅ Authenticated with Railway"

# Check if project is linked
echo "Checking project link..."
if ! railway status > /dev/null 2>&1; then
    echo "❌ No Railway project linked"
    echo "Please run: railway link"
    exit 1
fi

echo "✅ Project linked successfully"

# Deploy backend
echo "🚀 Deploying to Railway..."
railway deploy --service backend

echo "📊 Checking deployment status..."
railway status

echo "📋 Getting recent logs..."
railway logs --limit 50

echo "✅ Deployment script completed!"
echo "Check the logs above for any issues."
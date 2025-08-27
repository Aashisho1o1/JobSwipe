#!/bin/bash

echo "🚀 Installing MCP Dependencies for JobSwipe AI..."

# Navigate to backend
cd backend

echo "📦 Installing Python packages..."
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client playwright

echo "🎭 Installing Playwright browsers..."
playwright install chromium

echo "🔧 Setting up environment..."

# Create sample .env if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating sample .env file..."
    cat > .env << EOL
# Core API Configuration
OPENAI_API_KEY=your_openai_key_here
DATABASE_URL=your_postgres_url_here

# MCP Google Sheets Integration
GOOGLE_CREDENTIALS_PATH=credentials.json
GOOGLE_SPREADSHEET_ID=your_spreadsheet_id_here

# CORS Configuration
ALLOWED_ORIGINS=http://localhost:3000,https://jobswipe-ai.vercel.app
EOL
    echo "✅ Created .env file - please update with your credentials"
else
    echo "✅ .env file already exists"
fi

echo "📊 Setting up Google Sheets credentials..."
echo "
To complete MCP setup:

1. Go to Google Cloud Console
2. Enable Google Sheets API
3. Create service account credentials
4. Download JSON file as 'credentials.json'
5. Update GOOGLE_SPREADSHEET_ID in .env

Quick start template:
https://docs.google.com/spreadsheets/d/NEW/edit#gid=0

Add headers: URL | Status | Notes
"

cd ../frontend

echo "📱 Installing frontend dependencies..."
npm install

echo "🎉 MCP Installation Complete!"
echo "
Next steps:
1. Update backend/.env with your credentials
2. Create a Google Sheet with job URLs
3. Run: npm run dev (frontend) & uvicorn main:app (backend)
4. Navigate to /mcp-dashboard to test automation
"

# JobSwipe AI - Deployment Guide

## 🚀 Production Deployment Checklist

### 1. Database Setup (Railway PostgreSQL)

1. **Create Railway Project:**
   ```bash
   # Visit railway.app and create a new project
   # Add PostgreSQL service to your project
   ```

2. **Get Database URL:**
   - Copy the PostgreSQL connection URL from Railway dashboard
   - Format: `postgresql://username:password@host:port/database`

3. **Environment Variables:**
   ```bash
   # In your Railway service, set these environment variables:
   DATABASE_URL=postgresql://username:password@host:port/database
   OPENAI_API_KEY=your_openai_key_here
   ENVIRONMENT=production
   DEBUG=false
   ```

### 2. Backend Deployment (Railway)

1. **Deploy to Railway:**
   ```bash
   # Connect your GitHub repo to Railway
   # Railway will auto-detect Python and use requirements.txt
   ```

2. **Environment Setup:**
   - Set all required environment variables in Railway dashboard
   - Ensure `DATABASE_URL` points to your PostgreSQL service
   - Add your `OPENAI_API_KEY` for AI features

3. **Health Check:**
   - Visit `https://your-app.railway.app/docs` to verify API is running
   - Check `/dashboard/stats` endpoint for database connectivity

### 3. Frontend Deployment (Vercel)

1. **Deploy to Vercel:**
   ```bash
   # Connect your GitHub repo to Vercel
   # Vercel will auto-detect Next.js
   ```

2. **Environment Variables:**
   ```bash
   # In Vercel dashboard, set:
   NEXT_PUBLIC_API_URL=https://your-backend.railway.app
   ```

3. **Build Settings:**
   - Build Command: `npm run build`
   - Output Directory: `.next`
   - Install Command: `npm install`

### 4. Configuration Updates

1. **CORS Settings:**
   - Update `ALLOWED_ORIGINS` in backend `.env` to include your Vercel domain
   - Format: `https://jobswipe-ai.vercel.app`

2. **API Endpoints:**
   - Update frontend API calls to use production backend URL
   - Test all endpoints: job creation, swiping, follow-up questions

### 5. Testing Checklist

- [ ] Job URL import works (LinkedIn, Indeed, Handshake)
- [ ] AI summarization generates properly 
- [ ] TikTok-style swiping functions correctly
- [ ] Follow-up questions appear and can be resolved
- [ ] Application assistant provides guidance
- [ ] MCP spreadsheet export works
- [ ] All database operations function (create, read, update)
- [ ] Mobile responsiveness works

## 🔧 Local Development Setup

### Quick Start
```bash
# Clone the repository
git clone <your-repo-url>
cd jobswipe-ai

# Set up backend
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your keys and Railway database URL
python main.py

# Set up frontend (new terminal)
cd frontend
npm install
npm run dev
```

### Database Setup for Local Development

1. **Option 1: Use Railway PostgreSQL**
   - Create Railway PostgreSQL service
   - Copy DATABASE_URL to your local `.env`
   - App will create tables automatically

2. **Option 2: Local PostgreSQL**
   ```bash
   # Install PostgreSQL locally
   brew install postgresql  # macOS
   # or use Docker
   docker run --name jobswipe-postgres -e POSTGRES_PASSWORD=password -d -p 5432:5432 postgres
   
   # Set environment variables
   PGHOST=localhost
   PGPORT=5432
   PGUSER=postgres
   PGPASSWORD=password
   PGDATABASE=jobswipe
   ```

## 🎯 Key Features Deployed

### ✅ Core System
- **PostgreSQL Database** with Railway integration
- **Modern FastAPI** with lifespan management
- **Production-Ready Error Handling**
- **Clean Architecture** with separate modules

### ✅ Intelligent Features
- **AI Job Mentor** with follow-up questions
- **Priority-Based Guidance** (high/medium/low)
- **Smart Application Assistant** (Tier 2)
- **Real-time Progress Tracking**

### ✅ User Experience
- **TikTok-Style Interface** with smooth animations
- **Mobile-First Design** for on-the-go use
- **Encouraging Mentor Tone** for motivation
- **Quick Response Options** for efficiency

### ✅ MCP Integration
- **Seamless Spreadsheet Export**
- **Application Status Tracking**  
- **Dashboard Analytics**
- **Follow-up Management**

## 📊 Monitoring & Maintenance

### Health Checks
- **Backend:** `GET /dashboard/stats` - Returns application statistics
- **Database:** Connection pool status in logs
- **AI Features:** OpenAI API response times

### Logs & Debugging
```bash
# Railway logs
railway logs

# Check database connections
# Check AI API responses
# Monitor job processing errors
```

### Scaling Considerations
- **Database:** Railway PostgreSQL auto-scales
- **Backend:** Railway supports auto-scaling
- **Frontend:** Vercel provides global CDN
- **AI Calls:** Monitor OpenAI usage and costs

## 🎉 Success Metrics

### Technical Metrics
- **Response Times:** < 2s for job processing
- **Database Performance:** < 100ms for queries
- **AI Processing:** < 5s for job summarization
- **Uptime:** 99.9% availability target

### User Experience Metrics
- **Job Processing Success Rate:** > 95%
- **Follow-up Question Relevance:** User satisfaction
- **Application Assistant Usage:** Tracking engagement
- **Mobile Experience:** Responsive design quality

---

**Ready to Ship! 🚀**

The system is production-ready with modern architecture, intelligent AI features, and seamless user experience. Perfect for launching to users and gathering feedback for iteration.
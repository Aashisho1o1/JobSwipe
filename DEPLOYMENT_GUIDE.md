# 🚀 JobSwipe AI Deployment Guide

Complete guide for deploying JobSwipe AI with **Railway** (backend + database) and **Vercel** (frontend).

## 📋 Prerequisites

### Required Tools
```bash
# Install Railway CLI
npm install -g @railway/cli

# Install Vercel CLI  
npm install -g vercel
```

### Required Accounts
- [Railway Account](https://railway.app) (free tier available)
- [Vercel Account](https://vercel.com) (free tier available)
- [OpenAI API Key](https://platform.openai.com/api-keys) (required)

---

## 🔧 Railway Backend Deployment

### Step 1: Setup Railway Project

```bash
# Login to Railway
railway login

# Create new project
railway new
# Choose: "Deploy from current directory"
# Name: jobswipe-ai-backend

# Navigate to backend directory
cd backend
```

### Step 2: Add PostgreSQL Database

```bash
# Add PostgreSQL service to your project
railway add -s postgresql

# Railway will automatically provide database connection variables:
# DATABASE_URL, PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE
```

### Step 3: Configure Environment Variables

```bash
# Set required environment variables
railway variables set OPENAI_API_KEY=your_openai_api_key_here
railway variables set ANTHROPIC_API_KEY=your_anthropic_key_here
railway variables set ALLOWED_ORIGINS=https://your-vercel-app.vercel.app,http://localhost:3000

# Optional: Set TheirStack API key
railway variables set THEIRSTACK_API_KEY=your_theirstack_key_here
```

### Step 4: Deploy Backend

```bash
# Deploy to Railway
railway up

# Watch deployment logs
railway logs

# Get your backend URL
railway status
# Copy the URL - you'll need it for Vercel setup
```

### Step 5: Initialize Database

```bash
# Run database initialization (one-time setup)
railway run python init_db.py
```

---

## 🌐 Vercel Frontend Deployment

### Step 1: Setup Vercel Project

```bash
# Navigate to project root
cd ..

# Login to Vercel
vercel login

# Deploy frontend
vercel --cwd frontend

# Choose:
# Set up and deploy? [Y/n] y
# Which scope? [Your account]
# Found project "frontend". Link to it? [Y/n] y
# Overwrite settings? [y/N] n
```

### Step 2: Configure Environment Variables

```bash
# Set the API URL (replace with your Railway URL)
vercel env add NEXT_PUBLIC_API_URL production
# Enter: https://your-railway-backend.railway.app

# For staging/preview (optional)
vercel env add NEXT_PUBLIC_API_URL preview
# Enter: https://your-railway-backend.railway.app
```

### Step 3: Update CORS Settings

Go back to Railway and update CORS with your Vercel URL:

```bash
# Update allowed origins with your Vercel domain
railway variables set ALLOWED_ORIGINS=https://your-vercel-app.vercel.app,http://localhost:3000

# Redeploy backend to apply changes
railway up
```

---

## 🔄 Environment Variables Summary

### Railway (Backend)
| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | ✅ Yes | OpenAI API key for AI features |
| `DATABASE_URL` | 🔄 Auto | PostgreSQL connection (auto-provided) |
| `ALLOWED_ORIGINS` | ✅ Yes | CORS origins (Vercel URL + localhost) |
| `ANTHROPIC_API_KEY` | ❓ Optional | Claude API key for enhanced features |
| `THEIRSTACK_API_KEY` | ❓ Optional | Job data enhancement service |

### Vercel (Frontend)
| Variable | Required | Description |
|----------|----------|-------------|
| `NEXT_PUBLIC_API_URL` | ✅ Yes | Railway backend URL |

---

## 🧪 Testing Deployment

### 1. Backend Health Check
```bash
# Test Railway backend
curl https://your-railway-app.railway.app/docs
# Should return FastAPI documentation
```

### 2. Frontend Connectivity
- Visit your Vercel URL
- Try adding a job URL
- Check browser console for any CORS errors

### 3. Database Connection
```bash
# Check Railway logs for database connection
railway logs

# Look for: "✅ Database initialized successfully"
```

---

## 🐛 Common Issues & Fixes

### Backend Issues

**❌ Database connection failed**
```bash
# Check if PostgreSQL service is running
railway ps

# Restart if needed
railway up
```

**❌ CORS errors in frontend**
```bash
# Update ALLOWED_ORIGINS with correct Vercel URL
railway variables set ALLOWED_ORIGINS=https://your-actual-vercel-url.vercel.app,http://localhost:3000
railway up
```

### Frontend Issues

**❌ API calls failing**
```bash
# Check if NEXT_PUBLIC_API_URL is set correctly
vercel env ls

# Update if needed
vercel env add NEXT_PUBLIC_API_URL production
```

**❌ Build failures**
```bash
# Check build logs
vercel logs

# Often fixed by clearing cache
vercel --force
```

---

## 📊 Monitoring & Maintenance

### Railway Monitoring
```bash
# View logs
railway logs --tail

# Check resource usage
railway status

# Monitor database
railway connect postgresql
```

### Vercel Monitoring
```bash
# View deployment logs
vercel logs

# Check function performance
vercel inspect

# Analytics dashboard
# Visit: https://vercel.com/dashboard/analytics
```

---

## 🔄 Updates & Redeployment

### Backend Updates
```bash
cd backend
# Make your changes
railway up
```

### Frontend Updates
```bash
cd frontend
# Make your changes
vercel --prod
```

### Database Migrations
```bash
# For schema changes, modify database.py then run:
railway run python init_db.py
```

---

## 💰 Cost Optimization

### Railway Free Tier Limits
- $5/month usage credit
- 500 hours execution time
- Shared CPU/memory

### Vercel Free Tier Limits
- 100GB bandwidth/month
- 1000 function invocations/day
- 100GB-hours compute

### Tips to Stay Within Limits
1. **Optimize images** - Use Next.js Image optimization
2. **Cache responses** - Implement Redis for frequent queries
3. **Database indexing** - Already configured in schema
4. **Monitor usage** - Check dashboards regularly

---

## 🆘 Support Resources

- **Railway Docs**: https://docs.railway.app
- **Vercel Docs**: https://vercel.com/docs
- **FastAPI Deployment**: https://fastapi.tiangolo.com/deployment/
- **Next.js Deployment**: https://nextjs.org/docs/deployment

---

## ✅ Deployment Checklist

### Pre-deployment
- [ ] OpenAI API key obtained
- [ ] Railway CLI installed and authenticated
- [ ] Vercel CLI installed and authenticated
- [ ] All code committed to repository

### Railway Backend
- [ ] Railway project created
- [ ] PostgreSQL service added
- [ ] Environment variables configured
- [ ] Backend deployed successfully
- [ ] Database initialized
- [ ] Health check passes (`/docs` endpoint)

### Vercel Frontend
- [ ] Vercel project connected
- [ ] NEXT_PUBLIC_API_URL configured
- [ ] Frontend deployed successfully
- [ ] Can access application
- [ ] API calls working (check browser console)

### Final Verification
- [ ] Full user flow works (add job → swipe → apply)
- [ ] No CORS errors
- [ ] AI features functional (job summarization)
- [ ] Follow-up system working
- [ ] Both staging and production environments tested

---

**🎉 Congratulations! Your JobSwipe AI application is now live!**

Frontend: `https://your-app.vercel.app`  
Backend: `https://your-app.railway.app`  
API Docs: `https://your-app.railway.app/docs`
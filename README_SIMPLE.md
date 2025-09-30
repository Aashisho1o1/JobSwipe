# JobSwipe AI - Simplified Job Processing Platform

> **Simple, powerful job application automation using n8n** (free alternative to Zapier)

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![n8n](https://img.shields.io/badge/n8n-automation-orange.svg)](https://n8n.io/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## 🎯 What is JobSwipe AI?

**JobSwipe AI** is a simplified job application automation platform that takes any job URL, scrapes it, analyzes it with AI, and organizes everything for you.

### Core Workflow
```
Job URL → Scrape Page → AI Analysis → Database → Google Sheets
```

**No complex interfaces.** Just paste a URL and let automation do the work.

---

## ✨ Features

### Current (Simplified Version 3.0)
- ✅ **Simple URL Processing**: Paste any job URL → Get structured data
- ✅ **n8n Automation**: Free, unlimited workflow automation (saves $240-$3,600/year vs Zapier!)
- ✅ **AI-Powered Analysis**: Extract responsibilities, qualifications, generate follow-up questions
- ✅ **Dual Mode**: Works with or without n8n (fallback to local processing)
- ✅ **Google Sheets Integration**: Auto-sync to your job tracking spreadsheet
- ✅ **PostgreSQL Database**: Persistent storage with full job history
- ✅ **REST API**: Clean, documented FastAPI backend

### Future (TikTok-Style Interface)
- 🔄 Swipeable job cards (TikTok-style UI)
- 🔄 ML preference learning
- 🔄 Smart job recommendations

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL (or use Railway/Supabase)
- n8n account ([free cloud](https://n8n.cloud) or [self-hosted](https://docs.n8n.io/hosting/))
- OpenAI API key (for AI analysis)

### 1. Clone Repository
```bash
git clone https://github.com/Aashisho1o1/JobSwipe.git
cd JobSwipe/jobswipe-ai
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your credentials
```

### 3. Environment Variables
Create `.env` file:
```bash
# Database (PostgreSQL)
DATABASE_URL=postgresql://user:password@host:5432/jobswipe

# OpenAI (for AI analysis)
OPENAI_API_KEY=sk-your-openai-key

# n8n (optional but recommended)
N8N_WEBHOOK_URL=https://your-n8n-instance.com/webhook/jobswipe-webhook
N8N_API_KEY=your_n8n_api_key

# Google Sheets (optional)
GOOGLE_SPREADSHEET_ID=your_spreadsheet_id
```

### 4. Run Backend
```bash
# Initialize database
python init_db.py

# Start API server
uvicorn simple_main:app --reload --port 8000
```

API will be available at: `http://localhost:8000`

### 5. Setup n8n Automation (Recommended)

**Option A: Import Pre-built Workflow**
1. Open your n8n instance
2. Go to Workflows → Import
3. Upload `n8n-workflow-template.json`
4. Configure credentials (OpenAI, Google Sheets)
5. Activate workflow

**Option B: Manual Setup**
Follow detailed guide: [N8N_SETUP_GUIDE.md](N8N_SETUP_GUIDE.md)

---

## 📖 Usage

### Process a Job URL

**With n8n automation:**
```bash
curl -X POST http://localhost:8000/jobs/process-url \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.linkedin.com/jobs/view/123456",
    "use_automation": true
  }'
```

**Without n8n (local processing):**
```bash
curl -X POST http://localhost:8000/jobs/process-url \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.linkedin.com/jobs/view/123456",
    "use_automation": false
  }'
```

### Get All Jobs
```bash
curl http://localhost:8000/jobs
```

### Get Specific Job
```bash
curl http://localhost:8000/jobs/{job_id}
```

### View API Documentation
Open in browser: `http://localhost:8000/docs`

---

## 🏗️ Architecture

### Simplified Stack
```
┌─────────────────┐
│   Job URL Input │
└────────┬────────┘
         │
    ┌────▼────┐
    │   n8n   │ (Automation Layer)
    │ Workflow│
    └────┬────┘
         │
    ┌────▼─────────────────┐
    │  JobSwipe API        │
    │  (FastAPI)           │
    ├──────────────────────┤
    │ • Process jobs       │
    │ • AI analysis        │
    │ • Database storage   │
    └────┬─────────────┬───┘
         │             │
    ┌────▼─────┐  ┌───▼──────────┐
    │PostgreSQL│  │ Google Sheets│
    └──────────┘  └──────────────┘
```

### Tech Stack
- **Backend**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL (asyncpg)
- **Automation**: n8n (replaces Zapier)
- **AI**: OpenAI GPT-3.5/4
- **Deployment**: Railway (backend), n8n Cloud
- **Integration**: Google Sheets API

---

## 💰 Cost Savings with n8n

| Item | Zapier | n8n | Savings |
|------|--------|-----|---------|
| **Monthly Cost** | $20-$300 | $0-$20 | **$240-$3,600/year** |
| **Workflows** | 20-Unlimited | Unlimited | ∞ |
| **Tasks/Month** | 750-50k | Unlimited | ∞ |
| **Custom Code** | Limited | Full JS/Python | 💪 |
| **Data Control** | Cloud only | Self-host option | 🔒 |

**Total Annual Savings: $240 - $3,600** 🎉

---

## 📁 Project Structure

```
jobswipe-ai/
├── backend/
│   ├── simple_main.py          # Main API (simplified)
│   ├── n8n_integration.py      # n8n automation handler
│   ├── database.py             # Database manager
│   ├── requirements.txt        # Python dependencies
│   └── .env                    # Environment config
├── n8n-workflow-template.json  # Ready-to-import n8n workflow
├── N8N_SETUP_GUIDE.md         # Detailed n8n setup guide
└── README.md                   # This file
```

---

## 🔧 API Endpoints

### Core Endpoints
- `POST /jobs/process-url` - Process a job URL
- `GET /jobs` - Get all jobs
- `GET /jobs/{job_id}` - Get specific job
- `DELETE /jobs/{job_id}` - Delete a job
- `GET /jobs/{job_id}/follow-ups` - Get follow-up questions

### n8n Integration
- `POST /webhooks/n8n-job-processed` - Receive data from n8n
- `GET /n8n/workflows` - Get n8n workflow status

### Utilities
- `GET /health` - Health check
- `GET /stats` - Application statistics
- `GET /docs` - Interactive API documentation

---

## 🚢 Deployment

### Backend (Railway)
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Deploy
railway up
```

### n8n Deployment

**Option 1: n8n Cloud** (Easiest)
- Sign up at [n8n.cloud](https://n8n.cloud)
- Import workflow template
- Configure and activate

**Option 2: Self-Hosted** (Free forever)
```bash
# Docker
docker run -d --restart unless-stopped \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  n8nio/n8n
```

**Option 3: Railway/Heroku**
- See [n8n deployment docs](https://docs.n8n.io/hosting/)

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details

---

## 🙏 Acknowledgments

- **n8n** - For providing free, open-source automation
- **FastAPI** - For the blazing-fast Python framework
- **OpenAI** - For powerful AI analysis
- **Railway** - For easy deployment

---

## 📞 Support

- 📧 Email: aahishsunar@gmail.com
- 🐛 Issues: [GitHub Issues](https://github.com/Aashisho1o1/JobSwipe/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/Aashisho1o1/JobSwipe/discussions)

---

## 🗺️ Roadmap

### v3.0 (Current) - Simplified Backend
- [x] Basic URL processing
- [x] n8n integration
- [x] AI job analysis
- [x] PostgreSQL storage
- [x] Google Sheets sync

### v3.1 (Next)
- [ ] Screenshot capture in n8n
- [ ] Email notifications
- [ ] Scheduled syncing
- [ ] Advanced follow-up questions

### v4.0 (Future) - TikTok Interface
- [ ] Swipeable job cards
- [ ] ML preference learning
- [ ] Smart recommendations
- [ ] Mobile-optimized UI

---

**Made with ❤️ by Aahish Sunar**

*Saving job seekers time and money, one automation at a time.* 🚀

# JobSwipe AI - TikTok for Job Discovery

> **Latest Update (Aug 2025)**: ✅ Complete system overhaul with PostgreSQL migration, full React frontend, and enhanced ML-driven follow-up system.

> **Swipe Through Jobs Like TikTok. Find Your Next Opportunity in Seconds.**

JobSwipe AI is a revolutionary job discovery platform that transforms the tedious process of job hunting into an engaging, TikTok-style experience. With intelligent follow-up questions, Tier 2 assisted applications, and seamless MCP integration, it's your personal job application mentor.

## 🚀 Quick Start

### Local Development
```bash
# Launch locally
./launch.sh
```

### Production Deployment
```bash
# Deploy to Railway + Vercel
./railway-deploy.sh

# Or follow the detailed guide
See DEPLOYMENT_GUIDE.md
```

### Manual Setup

#### Backend Setup
```bash
cd backend
pip install -r requirements.txt

# Add your API keys to .env file
cp .env.example .env
# Edit .env with your keys

python main.py
```

#### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

#### Database Setup (PostgreSQL)
The app uses PostgreSQL with Railway for production. For local development:
1. Set up a Railway PostgreSQL database
2. Add the `DATABASE_URL` to your `.env` file
3. The app will auto-create tables on startup

Access the app at `http://localhost:3000` with API at `http://localhost:8000`

## ✨ Key Features

### 🔥 TikTok-Style Job Discovery
- **Swipe Left**: Dismiss job
- **Swipe Right**: Shortlist job
- **Swipe Up**: Apply with AI assistant
- **Smooth Animations**: Framer Motion powered interface
- **Mobile-First Design**: Perfect for on-the-go job hunting

### 🤖 AI-Powered Job Processing
- **URL Import**: Paste LinkedIn, Indeed, Handshake URLs
- **Instant Analysis**: AI extracts and summarizes job details
- **Smart Summarization**: Key responsibilities and qualifications
- **Multi-Site Support**: Works with major job boards

### 🎓 Intelligent Job Mentor System
- **Smart Follow-up Questions**: AI generates personalized questions based on each job
- **Priority-Based Guidance**: High, medium, and low priority recommendations
- **Application Timeline**: November deadline awareness and urgency
- **Encouraging Feedback**: Mentor-style guidance to keep you motivated
- **Quick Response Options**: Pre-filled responses for common scenarios

### 🎯 Tier 2 Application Assistant
- **Cover Letter Guidance**: AI-generated key points to highlight
- **Resume Optimization**: Keywords to emphasize for each job
- **Common Questions**: Pre-answered application questions
- **Strategy Tips**: Application best practices and timing advice
- **One-Click Copy**: Copy guidance to clipboard
- **Direct Application**: Opens job page with prepared materials

### 📊 Seamless MCP Integration
- **Auto Export**: Export to Google Sheets or Excel with one click
- **Real-time Tracking**: Status updates and progress monitoring
- **Dashboard Analytics**: Application statistics and insights
- **Smart Notifications**: Follow-up reminders and deadline alerts
- **PostgreSQL Backend**: Scalable, production-ready database

## 🛠 Technology Stack

### Backend (Python)
- **FastAPI** - High-performance async API framework
- **PostgreSQL + AsyncPG** - Production-ready database with Railway
- **BeautifulSoup + HTTPX** - Web scraping for job details  
- **OpenAI API** - AI job summarization and follow-up questions
- **Modern Lifespan Management** - Proper startup/shutdown handling
- **Intelligent Follow-up System** - AI-powered mentor guidance

### Frontend (TypeScript)
- **Next.js 14** - React framework with App Router
- **Tailwind CSS** - Utility-first styling
- **Framer Motion** - Gesture animations
- **React Query** - Data fetching and caching
- **React Hot Toast** - User feedback

## 🎮 How It Works

1. **Add Jobs**: Paste any job URL (LinkedIn, Indeed, Handshake)
2. **AI Processing**: Automatically extracts and summarizes job details
3. **Swipe Interface**: Review jobs with TikTok-style gestures
4. **Smart Application**: Get personalized application assistance
5. **Track Progress**: Monitor applications in integrated spreadsheets

## 📱 User Experience

### Landing Page
- Clean, modern design with gradient backgrounds
- Clear value proposition
- One-click job URL input

### Job Cards
- Beautiful, mobile-optimized design
- Key job details at a glance
- Expandable full description
- Visual swipe indicators

### Application Assistant
- Comprehensive application guidance
- Copyable text snippets
- Direct job page integration
- Encouraging mentor tone

## 🔧 Configuration

### Environment Variables

**Backend (.env)**
```env
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here
THEIRSTACK_API_KEY=your_theirstack_api_key_here
```

### Supported Job Sites
- LinkedIn (Easy Apply and regular posts)
- Indeed (Quick Apply and detailed posts)  
- Handshake (university job boards)
- Most ATS systems with standard formats

## 📊 API Endpoints

### Job Management
- `POST /jobs/from-url` - Extract job from URL
- `GET /jobs` - Get all jobs
- `GET /jobs/shortlisted` - Get shortlisted jobs
- `POST /jobs/{id}/action` - Handle job actions

### MCP Integration
- `GET /export/spreadsheet` - Export data for spreadsheets
- `POST /jobs/{id}/update-status` - Update application status
- `GET /dashboard/stats` - Get application statistics

## 🎯 Target Audience

- **New Graduates**: Reduce decision fatigue in job hunting
- **Career Changers**: Efficiently explore new opportunities
- **Busy Professionals**: Quick, mobile-first job discovery
- **Students**: Campus recruiting made simple

## 🚀 Future Enhancements

- **Tier 1 Auto-Apply**: Full automation for supported sites
- **Background Music**: Relaxing audio for better UX
- **Advanced Filters**: Location, salary, experience level
- **Company Insights**: AI-powered company analysis
- **Interview Prep**: AI-generated interview questions

## 📈 Success Metrics

- **Reduced Decision Fatigue**: 10x faster job review process
- **Higher Application Quality**: AI-optimized applications
- **Better Organization**: Centralized job tracking
- **Increased Success Rate**: Mentor-guided applications

## 🤝 Contributing

This is a rapid prototype focused on core functionality. Future versions will include:
- Enhanced AI features
- More job site integrations
- Advanced application automation
- Premium features for power users

---

**Built with ❤️ for job seekers who want a better, faster, more intuitive job discovery experience.**
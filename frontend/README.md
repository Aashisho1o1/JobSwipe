# JobSwipe AI Frontend

TikTok-style job discovery interface built with Next.js 14.

## 🚀 Quick Start

```bash
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) to view the app.

## ✨ Features

- **TikTok-style swiping** with smooth animations
- **AI-powered job processing** from URLs
- **Intelligent follow-up system** with mentor guidance
- **Application assistant** with personalized tips
- **Mobile-first responsive design**
- **Real-time notifications** for follow-up questions

## 🛠 Built With

- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first styling
- **Framer Motion** - Smooth animations and gestures
- **React Query** - Data fetching and caching
- **React Hot Toast** - User notifications

## 📱 Components

- `JobCard.tsx` - Main swipeable job interface with gesture controls
- `URLInput.tsx` - Job URL input with AI processing
- `ApplicationAssistant.tsx` - Tier 2 application guidance modal
- `FollowUpSystem.tsx` - Intelligent mentor question system

## 🎯 Usage

1. **Add Jobs**: Click + button to paste job URLs from LinkedIn, Indeed, Handshake
2. **Swipe Interface**: 
   - ← Left: Dismiss job
   - → Right: Shortlist job
   - ↑ Up: Apply with AI assistant
3. **Follow-up Questions**: Answer personalized mentor questions
4. **Application Assistant**: Get guided help for applications
5. **Track Progress**: View shortlisted jobs and application status
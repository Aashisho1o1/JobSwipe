from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
from typing import List, Optional, Dict, Any
import requests
from bs4 import BeautifulSoup
import json
import os
from datetime import datetime, timedelta
import asyncio
from dotenv import load_dotenv

load_dotenv()

# Note: In production, install these packages:
# pip install asyncpg fastapi uvicorn openai beautifulsoup4 python-dotenv

app = FastAPI(title="JobSwipe AI API - Enhanced", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class JobURL(BaseModel):
    url: HttpUrl

class JobAction(BaseModel):
    action: str  # "shortlist", "dismiss", "apply"
    feedback: Optional[Dict[str, Any]] = None

class JobSummary(BaseModel):
    id: str
    title: str
    company: str
    location: str
    url: str
    responsibilities: List[str]
    qualifications: List[str]
    full_description: str
    salary: Optional[str] = None
    job_type: Optional[str] = None
    ai_confidence_score: Optional[float] = None

class ApplicationData(BaseModel):
    job_id: str
    prepared_fields: dict
    application_url: str
    instructions: str

class FollowUpResponse(BaseModel):
    question_id: int
    response: str
    additional_feedback: Optional[str] = None

class FeedbackSubmission(BaseModel):
    job_id: str
    feedback_type: str  # 'summary_quality', 'missing_info', 'accuracy', 'helpfulness'
    rating: int  # 1-5 scale
    comments: Optional[str] = None

# Simulated database operations (replace with actual PostgreSQL when ready)
class MockDatabaseManager:
    def __init__(self):
        self.jobs = {}
        self.follow_up_questions = []
        self.user_interactions = []
        self.notifications = []
        self.user_preferences = {}
    
    async def initialize(self):
        """Initialize database connection"""
        print("🚀 Mock database initialized. Replace with PostgreSQL connection.")
        return True
    
    async def store_job(self, job_data: Dict) -> str:
        """Store job in database"""
        job_id = f"job_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.jobs[job_id] = {
            **job_data,
            'id': job_id,
            'status': 'pending',
            'created_at': datetime.now(),
            'ai_confidence_score': 0.85
        }
        return job_id
    
    async def get_job(self, job_id: str) -> Optional[Dict]:
        """Get job by ID"""
        return self.jobs.get(job_id)
    
    async def get_all_jobs(self) -> List[Dict]:
        """Get all jobs"""
        return list(self.jobs.values())
    
    async def update_job_status(self, job_id: str, status: str):
        """Update job status"""
        if job_id in self.jobs:
            self.jobs[job_id]['status'] = status
    
    async def store_interaction(self, job_id: str, interaction_type: str, data: Dict):
        """Store user interaction"""
        interaction = {
            'job_id': job_id,
            'interaction_type': interaction_type,
            'data': data,
            'timestamp': datetime.now()
        }
        self.user_interactions.append(interaction)
    
    async def store_follow_up_question(self, question_data: Dict):
        """Store follow-up question"""
        question_data['id'] = len(self.follow_up_questions) + 1
        question_data['created_at'] = datetime.now()
        question_data['is_answered'] = False
        self.follow_up_questions.append(question_data)
    
    async def get_pending_questions(self, limit: int = 5) -> List[Dict]:
        """Get pending follow-up questions"""
        pending = [q for q in self.follow_up_questions if not q['is_answered']]
        return pending[:limit]
    
    async def answer_question(self, question_id: int, response: str):
        """Mark question as answered"""
        for q in self.follow_up_questions:
            if q['id'] == question_id:
                q['is_answered'] = True
                q['response'] = response
                q['answered_at'] = datetime.now()
                return True
        return False

# Initialize mock database
db = MockDatabaseManager()

class EnhancedFollowUpManager:
    """Enhanced follow-up system with seamless Q&A"""
    
    def __init__(self):
        self.question_templates = {
            'accuracy_check': "How accurate was our summary of the {title} role at {company}? (1-5 stars)",
            'missing_info': "What important details did we miss in the {title} job summary?",
            'preference_learning': "What attracted you most to {company}? This helps us find better matches.",
            'application_strategy': "Would you like personalized application tips for {title} positions?",
            'follow_up_timing': "When should we remind you about the {title} application?",
            'company_insights': "Want to know more about {company}'s culture and recent news?",
            'skill_gap_analysis': "Should we help identify skills to highlight for {title} roles?",
            'market_insights': "Interested in salary trends for {title} positions in {location}?"
        }
    
    async def generate_contextual_questions(self, job_id: str, action: str, job_data: Dict) -> List[Dict]:
        """Generate smart follow-up questions based on context"""
        questions = []
        
        if action == "shortlist":
            # Ask what attracted them
            questions.append({
                'job_id': job_id,
                'question_type': 'preference_learning',
                'question': self.question_templates['preference_learning'].format(company=job_data['company']),
                'response_type': 'multiple_choice',
                'options': ['Company reputation', 'Role responsibilities', 'Growth opportunities', 'Company culture', 'Compensation', 'Work-life balance'],
                'priority': 'high',
                'expires_in_hours': 24
            })
            
            # Offer application help
            questions.append({
                'job_id': job_id,
                'question_type': 'application_strategy',
                'question': f"Ready to apply for {job_data['title']}? I can help with:",
                'response_type': 'multiple_choice',
                'options': ['Custom cover letter', 'Resume optimization', 'Interview prep', 'Application reminders', 'All of the above'],
                'priority': 'high',
                'expires_in_hours': 12
            })
        
        elif action == "dismiss":
            # Learn from dismissal
            questions.append({
                'job_id': job_id,
                'question_type': 'preference_learning',
                'question': f"What didn't fit about the {job_data['title']} role? (Helps improve recommendations)",
                'response_type': 'multiple_choice',
                'options': ['Location', 'Salary range', 'Job level', 'Company size', 'Industry', 'Requirements'],
                'priority': 'medium',
                'expires_in_hours': 48
            })
        
        elif action == "apply":
            # Immediate feedback on helpfulness
            questions.append({
                'job_id': job_id,
                'question_type': 'accuracy_check',
                'question': f"How helpful was our application assistant for {job_data['title']}?",
                'response_type': 'rating',
                'scale': 5,
                'priority': 'high',
                'expires_in_hours': 6
            })
            
            # Set up follow-up tracking
            questions.append({
                'job_id': job_id,
                'question_type': 'follow_up_timing',
                'question': f"When should I remind you to follow up on your {job_data['title']} application?",
                'response_type': 'multiple_choice',
                'options': ['1 week', '2 weeks', '1 month', 'When I hear back', 'Don\'t remind me'],
                'priority': 'medium',
                'expires_in_hours': 24
            })
        
        # Always ask for summary accuracy (but with lower priority for frequent users)
        questions.append({
            'job_id': job_id,
            'question_type': 'accuracy_check',
            'question': f"Rate our AI summary accuracy for {job_data['title']} (1-5 stars)",
            'response_type': 'rating',
            'scale': 5,
            'priority': 'low',
            'expires_in_hours': 72
        })
        
        return questions
    
    async def process_response(self, question_id: int, response: str, job_id: str) -> Dict[str, Any]:
        """Process user response and trigger appropriate actions"""
        
        # Get the question details
        question = None
        for q in db.follow_up_questions:
            if q['id'] == question_id:
                question = q
                break
        
        if not question:
            return {'status': 'error', 'message': 'Question not found'}
        
        # Mark as answered
        await db.answer_question(question_id, response)
        
        actions_triggered = []
        
        # Process based on question type
        if question['question_type'] == 'preference_learning':
            actions_triggered.append(await self.update_user_preferences(response, job_id))
        
        elif question['question_type'] == 'application_strategy':
            if 'All of the above' in response or 'cover letter' in response.lower():
                actions_triggered.append(await self.schedule_application_help(job_id, 'cover_letter'))
            if 'All of the above' in response or 'resume' in response.lower():
                actions_triggered.append(await self.schedule_application_help(job_id, 'resume'))
            if 'All of the above' in response or 'interview' in response.lower():
                actions_triggered.append(await self.schedule_application_help(job_id, 'interview'))
            if 'All of the above' in response or 'reminders' in response.lower():
                actions_triggered.append(await self.schedule_application_reminders(job_id))
        
        elif question['question_type'] == 'follow_up_timing':
            if response != 'Don\'t remind me':
                actions_triggered.append(await self.schedule_follow_up_reminder(job_id, response))
        
        elif question['question_type'] == 'accuracy_check':
            actions_triggered.append(await self.process_accuracy_feedback(job_id, response))
        
        return {
            'status': 'success',
            'message': f'Thanks for your feedback! {len(actions_triggered)} actions triggered.',
            'actions_triggered': actions_triggered,
            'next_question': await self.get_next_priority_question()
        }
    
    async def update_user_preferences(self, response: str, job_id: str) -> str:
        """Update user preferences based on feedback"""
        job = await db.get_job(job_id)
        if not job:
            return "No job found for preference update"
        
        # Simple preference mapping (would be more sophisticated in production)
        if 'Company culture' in response:
            db.user_preferences['values_culture'] = True
        elif 'Growth opportunities' in response:
            db.user_preferences['values_growth'] = True
        elif 'Work-life balance' in response:
            db.user_preferences['values_work_life_balance'] = True
        
        return f"Updated preferences based on your interest in {response}"
    
    async def schedule_application_help(self, job_id: str, help_type: str) -> str:
        """Schedule personalized application assistance"""
        # In production, this would schedule MCP notifications or email
        return f"Scheduled {help_type} assistance for job {job_id}"
    
    async def schedule_application_reminders(self, job_id: str) -> str:
        """Schedule application deadline reminders"""
        # In production, this would integrate with calendar and notification systems
        return f"Set up application reminders for job {job_id}"
    
    async def schedule_follow_up_reminder(self, job_id: str, timing: str) -> str:
        """Schedule follow-up reminders"""
        # Parse timing and schedule
        if '1 week' in timing:
            reminder_date = datetime.now() + timedelta(weeks=1)
        elif '2 weeks' in timing:
            reminder_date = datetime.now() + timedelta(weeks=2)
        elif '1 month' in timing:
            reminder_date = datetime.now() + timedelta(days=30)
        else:
            return "No reminder scheduled"
        
        return f"Scheduled follow-up reminder for {reminder_date.strftime('%Y-%m-%d')}"
    
    async def process_accuracy_feedback(self, job_id: str, rating: str) -> str:
        """Process AI accuracy feedback"""
        try:
            score = int(rating)
            if score >= 4:
                return "Great! Our AI is learning from your positive feedback."
            elif score >= 3:
                return "Thanks! We'll work on improving our summaries."
            else:
                return "We appreciate your feedback and will improve our AI accuracy."
        except:
            return "Thanks for your feedback on our AI summaries!"
    
    async def get_next_priority_question(self) -> Optional[Dict]:
        """Get the next highest priority question"""
        pending = await db.get_pending_questions(1)
        return pending[0] if pending else None

# Initialize follow-up manager
follow_up_manager = EnhancedFollowUpManager()

# API Routes
@app.on_event("startup")
async def startup_event():
    await db.initialize()

def extract_job_from_url(url: str) -> dict:
    """Extract job details from various job site URLs"""
    # Mock implementation for demo
    return {
        "title": "Senior Software Engineer",
        "company": "TechCorp Inc",
        "location": "San Francisco, CA",
        "description": "We are looking for a senior software engineer to join our team...",
        "url": str(url)
    }

def summarize_job_with_ai(job_data: dict) -> dict:
    """Use AI to summarize job description - mock implementation"""
    return {
        "responsibilities": [
            "Develop and maintain web applications",
            "Collaborate with cross-functional teams",
            "Code review and mentoring junior developers"
        ],
        "qualifications": [
            "5+ years of software development experience",
            "Proficiency in Python and JavaScript",
            "Experience with cloud platforms"
        ]
    }

@app.post("/jobs/from-url", response_model=JobSummary)
async def create_job_from_url(job_url: JobURL, background_tasks: BackgroundTasks):
    """Extract and summarize job from URL with enhanced follow-up"""
    
    # Extract job data from URL
    job_data = extract_job_from_url(str(job_url.url))
    
    # Summarize with AI
    summary = summarize_job_with_ai(job_data)
    
    # Store in database
    job_id = await db.store_job({
        **job_data,
        'responsibilities': summary['responsibilities'],
        'qualifications': summary['qualifications']
    })
    
    # Generate immediate follow-up questions
    background_tasks.add_task(
        generate_post_extraction_questions, 
        job_id, 
        job_data
    )
    
    return JobSummary(
        id=job_id,
        title=job_data['title'],
        company=job_data['company'],
        location=job_data['location'],
        url=job_data['url'],
        responsibilities=summary['responsibilities'],
        qualifications=summary['qualifications'],
        full_description=job_data['description'],
        ai_confidence_score=0.85
    )

async def generate_post_extraction_questions(job_id: str, job_data: Dict):
    """Generate questions after job extraction"""
    questions = await follow_up_manager.generate_contextual_questions(
        job_id, "extract", job_data
    )
    
    for question in questions:
        await db.store_follow_up_question(question)

@app.post("/jobs/{job_id}/action")
async def handle_job_action(job_id: str, action: JobAction, background_tasks: BackgroundTasks):
    """Handle job actions with enhanced follow-up system"""
    
    job = await db.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Store interaction
    await db.store_interaction(job_id, action.action, action.feedback or {})
    
    # Update job status
    if action.action == "apply":
        await db.update_job_status(job_id, "applying")
        
        # Generate application assistance
        application_data = prepare_application_assistance(job)
        
        # Generate contextual follow-up questions
        background_tasks.add_task(
            generate_action_follow_up, 
            job_id, 
            action.action, 
            job
        )
        
        return application_data
    
    else:
        # Update job status
        status = "shortlisted" if action.action == "shortlist" else "dismissed"
        await db.update_job_status(job_id, status)
        
        # Generate contextual follow-up questions
        background_tasks.add_task(
            generate_action_follow_up, 
            job_id, 
            action.action, 
            job
        )
        
        return {"status": "success", "action": action.action}

async def generate_action_follow_up(job_id: str, action: str, job_data: Dict):
    """Generate follow-up questions based on user action"""
    questions = await follow_up_manager.generate_contextual_questions(
        job_id, action, job_data
    )
    
    for question in questions:
        await db.store_follow_up_question(question)

def prepare_application_assistance(job_data) -> ApplicationData:
    """Prepare application assistance for Tier 2 system"""
    
    # Mock application assistance (would use AI in production)
    assistance_data = {
        "cover_letter_points": [
            f"Highlight your experience relevant to {job_data['title']}",
            f"Express enthusiasm for {job_data['company']}'s mission",
            "Connect your skills to the specific job requirements"
        ],
        "resume_keywords": [
            "Python", "JavaScript", "Team Leadership", "Agile Development"
        ],
        "common_questions": {
            "Why this role?": f"This {job_data['title']} position aligns perfectly with my career goals...",
            "Why our company?": f"I'm excited about {job_data['company']}'s innovative approach..."
        },
        "strategy_tips": [
            "Apply within 48 hours for best visibility",
            "Follow up after one week if no response",
            "Research the hiring manager on LinkedIn"
        ]
    }
    
    return ApplicationData(
        job_id=job_data['id'],
        prepared_fields=assistance_data,
        application_url=job_data['url'],
        instructions="Your personalized application guidance is ready!"
    )

@app.get("/follow-up/questions")
async def get_follow_up_questions(limit: int = 3):
    """Get pending follow-up questions for the user"""
    questions = await db.get_pending_questions(limit)
    
    return {
        "questions": questions,
        "total_pending": len(questions),
        "message": "Answer these to help us serve you better!" if questions else "All caught up! 🎉"
    }

@app.post("/follow-up/respond")
async def respond_to_follow_up(response: FollowUpResponse):
    """Respond to a follow-up question"""
    
    result = await follow_up_manager.process_response(
        response.question_id, 
        response.response, 
        ""  # job_id would be retrieved from question
    )
    
    return result

@app.post("/feedback/submit")
async def submit_feedback(feedback: FeedbackSubmission):
    """Submit feedback on AI performance"""
    
    # Store feedback
    await db.store_interaction(
        feedback.job_id, 
        "feedback", 
        {
            "feedback_type": feedback.feedback_type,
            "rating": feedback.rating,
            "comments": feedback.comments
        }
    )
    
    # Generate follow-up questions based on feedback
    if feedback.rating <= 3:
        await db.store_follow_up_question({
            'job_id': feedback.job_id,
            'question_type': 'improvement_suggestion',
            'question': "How can we improve our AI summaries? Your input helps us learn!",
            'response_type': 'text',
            'priority': 'high'
        })
    
    return {
        "status": "success",
        "message": "Thanks for your feedback! We're continuously improving.",
        "improvement_triggered": feedback.rating <= 3
    }

@app.get("/jobs", response_model=List[JobSummary])
async def get_jobs():
    """Get all jobs"""
    jobs = await db.get_all_jobs()
    
    return [
        JobSummary(
            id=job['id'],
            title=job['title'],
            company=job['company'],
            location=job['location'],
            url=job['url'],
            responsibilities=job['responsibilities'],
            qualifications=job['qualifications'],
            full_description=job['full_description'],
            ai_confidence_score=job.get('ai_confidence_score', 0.0)
        )
        for job in jobs
    ]

@app.get("/jobs/shortlisted", response_model=List[JobSummary])
async def get_shortlisted_jobs():
    """Get shortlisted jobs"""
    jobs = await db.get_all_jobs()
    shortlisted = [job for job in jobs if job.get('status') == 'shortlisted']
    
    return [
        JobSummary(
            id=job['id'],
            title=job['title'],
            company=job['company'],
            location=job['location'],
            url=job['url'],
            responsibilities=job['responsibilities'],
            qualifications=job['qualifications'],
            full_description=job['full_description']
        )
        for job in shortlisted
    ]

@app.get("/dashboard/insights")
async def get_user_insights():
    """Get personalized insights based on user behavior"""
    
    # Analyze user interactions
    total_jobs = len(db.jobs)
    shortlisted = len([j for j in db.jobs.values() if j.get('status') == 'shortlisted'])
    applied = len([j for j in db.jobs.values() if j.get('status') == 'applying'])
    
    insights = {
        "engagement_stats": {
            "total_jobs_viewed": total_jobs,
            "shortlisted": shortlisted,
            "applied": applied,
            "conversion_rate": (applied / total_jobs * 100) if total_jobs > 0 else 0
        },
        "preferences_learned": db.user_preferences,
        "pending_follow_ups": len(await db.get_pending_questions()),
        "recommendations": [
            "You seem to prefer tech companies - we'll prioritize those!",
            "Consider applying to 2-3 shortlisted positions this week",
            "Your application success rate is above average 🎉"
        ]
    }
    
    return insights

@app.get("/export/mcp-data")
async def export_for_mcp():
    """Export comprehensive data for MCP integration"""
    
    jobs = await db.get_all_jobs()
    interactions = db.user_interactions
    follow_ups = db.follow_up_questions
    
    mcp_export = {
        "export_timestamp": datetime.now().isoformat(),
        "jobs_data": jobs,
        "user_interactions": interactions,
        "follow_up_questions": follow_ups,
        "user_preferences": db.user_preferences,
        "spreadsheet_ready": True,
        "notification_config": {
            "email_reminders": True,
            "slack_integration": True,
            "webhook_endpoints": []
        }
    }
    
    return mcp_export

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

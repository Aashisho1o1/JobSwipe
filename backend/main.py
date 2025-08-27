from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
from typing import List, Optional
import requests
from bs4 import BeautifulSoup
import json
import os
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv
import asyncio
import logging

# Import our clean database and follow-up systems
from database import DatabaseManager
from follow_up_system import FollowUpManager, NotificationManager
from mcp_integration import get_mcp_orchestrator, MCPSpreadsheetTracker

load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize shared instances with proper dependency injection
db_manager = DatabaseManager()

# Safe OpenAI client initialization
openai_api_key = os.getenv("OPENAI_API_KEY")
if not openai_api_key:
    logger.warning("OPENAI_API_KEY not set - AI features will be limited")
    openai_client = None
else:
    openai_client = OpenAI(api_key=openai_api_key)

follow_up_manager = FollowUpManager(db_manager, openai_client)
notification_manager = NotificationManager()

# Modern FastAPI lifespan management
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await db_manager.initialize()
    # Start background task for processing notifications
    notification_task = asyncio.create_task(notification_processor())
    logger.info("JobSwipe AI API started successfully")
    
    yield
    
    # Shutdown
    notification_task.cancel()
    await db_manager.close()
    logger.info("JobSwipe AI API shutdown complete")

app = FastAPI(
    title="JobSwipe AI API", 
    version="2.0.0",
    description="TikTok-style job discovery with AI assistance and ML preference learning",
    lifespan=lifespan
)

# Get allowed origins from environment or use defaults
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,https://jobswipe-ai.vercel.app").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def notification_processor():
    """Background task to process pending notifications"""
    while True:
        try:
            await notification_manager.process_pending_notifications()
        except Exception as e:
            logger.error(f"Error processing notifications: {e}")
        await asyncio.sleep(60)  # Check every minute

class JobURL(BaseModel):
    url: HttpUrl

class JobAction(BaseModel):
    action: str  # "shortlist", "dismiss", "apply"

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

# Database initialization is now handled in the lifespan manager
# Using PostgreSQL with enhanced ML features and preference learning

@app.get("/health")
async def health_check():
    """Health check endpoint for deployment verification"""
    return {
        "status": "healthy",
        "service": "JobSwipe AI API",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "openai_available": openai_client is not None,
        "database_initialized": db_manager.pool is not None
    }

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "JobSwipe AI API",
        "version": "2.0.0",
        "docs": "/docs",
        "health": "/health"
    }

def extract_job_from_url(url: str) -> dict:
    """Extract job details from various job site URLs"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(str(url), headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract basic info (works for most job sites)
        title = ""
        company = ""
        location = ""
        description = ""
        
        # LinkedIn detection
        if "linkedin.com" in url:
            title_elem = soup.find('h1', class_='top-card-layout__title')
            title = title_elem.text.strip() if title_elem else ""
            
            company_elem = soup.find('a', class_='topcard__org-name-link')
            company = company_elem.text.strip() if company_elem else ""
            
            location_elem = soup.find('span', class_='topcard__flavor--bullet')
            location = location_elem.text.strip() if location_elem else ""
            
            desc_elem = soup.find('div', class_='show-more-less-html__markup')
            description = desc_elem.text.strip() if desc_elem else ""
        
        # Indeed detection
        elif "indeed.com" in url:
            title_elem = soup.find('h1', {'data-testid': 'jobsearch-JobInfoHeader-title'})
            title = title_elem.text.strip() if title_elem else ""
            
            company_elem = soup.find('span', {'data-testid': 'jobsearch-JobInfoHeader-companyName'})
            company = company_elem.text.strip() if company_elem else ""
            
            location_elem = soup.find('div', {'data-testid': 'jobsearch-JobInfoHeader-companyLocation'})
            location = location_elem.text.strip() if location_elem else ""
            
            desc_elem = soup.find('div', id='jobDescriptionText')
            description = desc_elem.text.strip() if desc_elem else ""
        
        # Generic fallback
        else:
            title_elem = soup.find('h1') or soup.find('title')
            title = title_elem.text.strip() if title_elem else ""
            
            # Try to find job description - simplified approach
            desc_elem = soup.find('div', class_='description') or soup.find('div', id='description')
            if desc_elem:
                description = desc_elem.text.strip()
            else:
                # Fallback to largest text block
                all_divs = soup.find_all('div')
                if all_divs:
                    description = max(all_divs, key=lambda x: len(x.get_text())).get_text().strip()
        
        return {
            "title": title,
            "company": company,
            "location": location,
            "description": description,
            "url": str(url)
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to extract job details: {str(e)}")

def summarize_job_with_ai(job_data: dict) -> dict:
    """Use AI to summarize job description into key points"""
    prompt = f"""
    You are a helpful recruiting assistant. Given the following job posting, extract and summarize the 3-4 most important responsibilities and the 3-4 most essential qualifications. Present them as two separate lists.

    Job Title: {job_data['title']}
    Company: {job_data['company']}
    Location: {job_data['location']}
    
    Job Description:
    {job_data['description']}
    
    Please return a JSON response with exactly this format:
    {{
        "responsibilities": ["responsibility 1", "responsibility 2", "responsibility 3"],
        "qualifications": ["qualification 1", "qualification 2", "qualification 3"]
    }}
    """
    
    if not openai_client:
        logger.warning("OpenAI client not available - returning fallback summary")
        return {
            "responsibilities": ["Extract job responsibilities", "Analyze requirements", "Complete tasks"],
            "qualifications": ["Relevant experience", "Required skills", "Education background"]
        }
    
    try:
        response = openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500
        )
        
        ai_response = (response.choices[0].message.content or "").strip()
        summary = json.loads(ai_response)
        
        return {
            "responsibilities": summary.get("responsibilities", []),
            "qualifications": summary.get("qualifications", [])
        }
    
    except Exception as e:
        # Fallback to basic extraction
        return {
            "responsibilities": ["Review job description for details"],
            "qualifications": ["See full job posting for requirements"]
        }

@app.post("/jobs/from-url", response_model=JobSummary)
async def create_job_from_url(job_url: JobURL):
    """Extract and summarize job from URL with follow-up generation"""
    
    try:
        # Extract job data from URL
        job_data = extract_job_from_url(str(job_url.url))
        
        # Summarize with AI
        summary = summarize_job_with_ai(job_data)
        
        # Prepare job data for database
        enhanced_job_data = {
            'title': job_data['title'],
            'company': job_data['company'],
            'location': job_data.get('location', ''),
            'url': job_data['url'],
            'responsibilities': summary['responsibilities'],
            'qualifications': summary['qualifications'],
            'full_description': job_data['description'],
            'ai_confidence_score': 0.85  # Default confidence
        }
        
        # Save to database using new system
        job_id = await db_manager.create_job(enhanced_job_data)
        
        # Generate intelligent follow-up questions
        await follow_up_manager.analyze_job_for_follow_ups(job_id, enhanced_job_data)
        
        return JobSummary(
            id=job_id,
            title=job_data['title'],
            company=job_data['company'],
            location=job_data.get('location', ''),
            url=job_data['url'],
            responsibilities=summary['responsibilities'],
            qualifications=summary['qualifications'],
            full_description=job_data['description'],
            ai_confidence_score=0.85
        )
        
    except Exception as e:
        logger.error(f"Error creating job from URL: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process job URL: {str(e)}")

@app.get("/jobs", response_model=List[JobSummary])
async def get_jobs():
    """Get all jobs with new database system"""
    try:
        jobs_data = await db_manager.get_jobs()
        
        jobs = []
        for row in jobs_data:
            jobs.append(JobSummary(
                id=row['id'],
                title=row['title'],
                company=row['company'],
                location=row['location'] or '',
                url=row['url'],
                responsibilities=json.loads(row['responsibilities']) if row['responsibilities'] else [],
                qualifications=json.loads(row['qualifications']) if row['qualifications'] else [],
                full_description=row['full_description'] or '',
                ai_confidence_score=row.get('ai_confidence_score', 0.8)
            ))
        
        return jobs
        
    except Exception as e:
        logger.error(f"Error fetching jobs: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch jobs")

@app.post("/jobs/{job_id}/action")
async def handle_job_action(job_id: str, action: JobAction):
    """Handle job actions with enhanced tracking and feedback"""
    
    try:
        # Get job data
        job_data = await db_manager.get_job(job_id)
        if not job_data:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Enhanced ML learning from user interaction
        metadata = {
            "timestamp": datetime.now().isoformat(),
            "confidence": 0.85  # This could come from frontend user interaction
        }
        
        # Use follow-up manager for ML feature extraction and learning
        await follow_up_manager.analyze_and_learn_from_interaction(
            job_id, action.action, metadata
        )
        
        if action.action == "apply":
            # Update status to applying
            await db_manager.update_job_status(job_id, "applying")
            
            # Generate assisted application data
            application_data = await prepare_application_assistance_v2(job_data)
            return application_data
            
        else:
            # Update job status
            status = "shortlisted" if action.action == "shortlist" else "dismissed"
            await db_manager.update_job_status(job_id, status)
            
            return {"status": "success", "action": action.action, "job_id": job_id}
            
    except Exception as e:
        logger.error(f"Error handling job action: {e}")
        raise HTTPException(status_code=500, detail="Failed to process job action")

async def prepare_application_assistance_v2(job_data: dict) -> ApplicationData:
    """Enhanced application assistance with follow-up integration"""
    
    try:
        # Get personalized guidance from follow-up manager
        guidance = await follow_up_manager.get_personalized_guidance(job_data['id'])
        
        # Generate AI-powered assistance
        prompt = f"""
        You are an expert career coach. Based on this job posting, prepare application assistance:
        
        Job: {job_data['title']} at {job_data['company']}
        Description: {job_data['full_description'][:500]}...
        
        Provide JSON with:
        {{
            "cover_letter_points": ["point 1", "point 2", "point 3"],
            "resume_keywords": ["keyword 1", "keyword 2", "keyword 3"],
            "common_questions": {{"question": "answer"}},
            "strategy_tips": ["tip 1", "tip 2", "tip 3"]
        }}
        """
        
        if not openai_client:
            logger.warning("OpenAI client not available - returning fallback assistance")
            assistance_data = {
                "cover_letter_points": ["Highlight relevant experience", "Match job requirements", "Show enthusiasm"],
                "resume_keywords": ["Professional skills", "Industry experience", "Technical abilities"],
                "common_questions": {"Why this role?": "Research the company and role thoroughly"},
                "strategy_tips": ["Customize your application", "Follow up professionally", "Prepare for interviews"]
            }
        else:
            response = openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=800
            )
            
            ai_response = (response.choices[0].message.content or "").strip()
            assistance_data = json.loads(ai_response)
        
    except Exception as e:
        logger.error(f"AI assistance generation failed: {e}")
        assistance_data = {
            "cover_letter_points": ["Highlight relevant experience", "Show enthusiasm for role", "Mention specific achievements"],
            "resume_keywords": ["Technical skills", "Leadership experience", "Problem solving"],
            "common_questions": {"Why this role?": "Express genuine interest in company mission"},
            "strategy_tips": ["Apply within 48 hours", "Research company culture", "Follow up after one week"]
        }
    
    return ApplicationData(
        job_id=job_data['id'],
        prepared_fields=assistance_data,
        application_url=job_data['url'],
        instructions="Your personalized application assistant is ready! Use the guidance below to apply successfully."
    )

@app.get("/jobs/shortlisted", response_model=List[JobSummary])
async def get_shortlisted_jobs():
    """Get shortlisted jobs with new system"""
    try:
        jobs_data = await db_manager.get_jobs(status="shortlisted")
        
        jobs = []
        for row in jobs_data:
            jobs.append(JobSummary(
                id=row['id'],
                title=row['title'],
                company=row['company'],
                location=row['location'] or '',
                url=row['url'],
                responsibilities=json.loads(row['responsibilities']) if row['responsibilities'] else [],
                qualifications=json.loads(row['qualifications']) if row['qualifications'] else [],
                full_description=row['full_description'] or '',
                ai_confidence_score=row.get('ai_confidence_score', 0.8)
            ))
        
        return jobs
        
    except Exception as e:
        logger.error(f"Error fetching shortlisted jobs: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch shortlisted jobs")

# Follow-up System Endpoints
@app.get("/follow-up/questions")
async def get_follow_up_questions():
    """Get pending follow-up questions for the user"""
    try:
        questions = await db_manager.get_pending_follow_ups()
        return {"questions": questions}
    except Exception as e:
        logger.error(f"Error fetching follow-up questions: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch follow-up questions")

@app.post("/follow-up/questions/{question_id}/resolve")
async def resolve_follow_up_question(question_id: int, response: dict):
    """Resolve a follow-up question with user response"""
    try:
        await db_manager.resolve_follow_up(question_id, response.get("response", ""))
        return {"status": "success", "message": "Follow-up question resolved"}
    except Exception as e:
        logger.error(f"Error resolving follow-up question: {e}")
        raise HTTPException(status_code=500, detail="Failed to resolve question")

@app.get("/guidance/{job_id}")
async def get_job_guidance(job_id: str):
    """Get personalized guidance for a specific job"""
    try:
        guidance = await follow_up_manager.get_personalized_guidance(job_id)
        return guidance
    except Exception as e:
        logger.error(f"Error getting job guidance: {e}")
        raise HTTPException(status_code=500, detail="Failed to get guidance")

# Enhanced MCP Integration Endpoints
@app.get("/export/spreadsheet")
async def export_to_spreadsheet():
    """Export job data for MCP spreadsheet integration"""
    try:
        # Get all jobs data
        all_jobs = await db_manager.get_jobs()
        shortlisted_jobs = await db_manager.get_jobs(status="shortlisted")
        stats = await db_manager.get_application_stats()
        
        # Format for spreadsheet export
        export_data = {
            "all_jobs": [
                {
                    "Job ID": job['id'],
                    "Title": job['title'],
                    "Company": job['company'],
                    "Location": job['location'],
                    "URL": job['url'],
                    "Status": job['status'],
                    "Date Added": job['created_at'],
                    "AI Confidence": job.get('ai_confidence_score', 0)
                }
                for job in all_jobs
            ],
            "shortlisted_jobs": [
                {
                    "Job ID": job['id'],
                    "Title": job['title'],
                    "Company": job['company'],
                    "Priority": "High",
                    "Application Status": "To Apply",
                    "Deadline": "",
                    "Notes": ""
                }
                for job in shortlisted_jobs
            ],
            "stats": stats,
            "export_ready": True,
            "timestamp": datetime.now().isoformat()
        }
        
        return export_data
        
    except Exception as e:
        logger.error(f"Error exporting spreadsheet data: {e}")
        raise HTTPException(status_code=500, detail="Failed to export data")

@app.post("/jobs/{job_id}/update-status")
async def update_application_status(job_id: str, status_update: dict):
    """Update application status with enhanced tracking"""
    try:
        await db_manager.update_application_status(
            job_id=job_id,
            status=status_update.get("status", ""),
            notes=status_update.get("notes", "")
        )
        
        return {"status": "success", "message": "Application status updated", "job_id": job_id}
        
    except Exception as e:
        logger.error(f"Error updating application status: {e}")
        raise HTTPException(status_code=500, detail="Failed to update status")

@app.get("/dashboard/stats")
async def get_dashboard_stats():
    """Get enhanced application dashboard statistics"""
    try:
        stats = await db_manager.get_application_stats()
        pending_questions = await db_manager.get_pending_follow_ups()
        
        enhanced_stats = {
            **stats,
            "pending_questions": len(pending_questions),
            "high_priority_questions": len([q for q in pending_questions if q.get('priority') == 'high']),
            "last_updated": datetime.now().isoformat()
        }
        
        return enhanced_stats
        
    except Exception as e:
        logger.error(f"Error getting dashboard stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to get statistics")

# New MCP Automation Endpoints
@app.post("/mcp/sync-sheets")
async def sync_from_google_sheets():
    """Sync jobs from Google Sheets and process them automatically"""
    try:
        orchestrator = await get_mcp_orchestrator()
        processed_count = await orchestrator.sync_jobs_from_sheets()
        
        return {
            "status": "success", 
            "processed_jobs": processed_count,
            "message": f"Successfully processed {processed_count} jobs from Google Sheets"
        }
        
    except Exception as e:
        logger.error(f"Error syncing from Google Sheets: {e}")
        raise HTTPException(status_code=500, detail="Failed to sync from Google Sheets")

@app.get("/mcp/dashboard")
async def get_mcp_dashboard():
    """Get comprehensive MCP dashboard with recent jobs, follow-ups, and stats"""
    try:
        orchestrator = await get_mcp_orchestrator()
        dashboard_data = await orchestrator.get_mcp_dashboard_data()
        
        return dashboard_data
        
    except Exception as e:
        logger.error(f"Error getting MCP dashboard: {e}")
        raise HTTPException(status_code=500, detail="Failed to get MCP dashboard")

@app.post("/mcp/process-url")
async def process_job_url_with_mcp(job_url: JobURL):
    """Process a single job URL with full MCP pipeline (screenshot + AI follow-ups)"""
    try:
        orchestrator = await get_mcp_orchestrator()
        
        # Create job entry for processing
        job_entry = {
            'url': str(job_url.url),
            'status': 'pending'
        }
        
        success = await orchestrator._process_single_job(job_entry)
        
        if success:
            return {
                "status": "success",
                "message": "Job processed successfully with screenshots and AI follow-ups",
                "url": str(job_url.url)
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to process job")
            
    except Exception as e:
        logger.error(f"Error processing job URL with MCP: {e}")
        raise HTTPException(status_code=500, detail="Failed to process job URL")

@app.get("/export/mcp-data")
async def export_mcp_data():
    """Export comprehensive data for MCP integration (legacy compatibility)"""
    try:
        # Legacy compatibility wrapper
        tracker = MCPSpreadsheetTracker()
        
        tracked_jobs = await tracker.get_tracked_jobs()
        application_updates = await tracker.get_application_updates()
        
        return {
            "tracked_jobs": tracked_jobs,
            "application_updates": application_updates,
            "export_timestamp": datetime.now().isoformat(),
            "mcp_version": "2.0"
        }
        
    except Exception as e:
        logger.error(f"Error exporting MCP data: {e}")
        raise HTTPException(status_code=500, detail="Failed to export MCP data")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
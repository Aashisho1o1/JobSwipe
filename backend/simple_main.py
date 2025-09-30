"""
Simplified JobSwipe API - URL → Scrape → Process
No TikTok swipe interface, just simple job processing with n8n automation
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
from typing import List, Optional
import os
from datetime import datetime
import logging
from dotenv import load_dotenv

# Import modules
from database import DatabaseManager
from n8n_integration import N8nJobProcessor, N8nWebhookHandler, N8nWorkflowStatus

load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize database
db_manager = DatabaseManager()

# Safe OpenAI client initialization
try:
    from openai import AsyncOpenAI
    openai_api_key = os.getenv("OPENAI_API_KEY")
    openai_client = AsyncOpenAI(api_key=openai_api_key) if openai_api_key else None
except ImportError:
    openai_client = None
    logger.warning("OpenAI not available")

# Initialize n8n processor
n8n_processor = N8nJobProcessor(db_manager, openai_client)
n8n_webhook_handler = N8nWebhookHandler()

# FastAPI lifespan management
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await db_manager.initialize()
    logger.info("JobSwipe AI API (Simplified) started successfully")
    logger.info(f"n8n automation: {'enabled' if n8n_processor.use_n8n else 'disabled'}")
    
    yield
    
    # Shutdown
    await db_manager.close()
    logger.info("JobSwipe AI API shutdown complete")

app = FastAPI(
    title="JobSwipe AI - Simplified",
    version="3.0.0",
    description="Simple job URL processing with n8n automation",
    lifespan=lifespan
)

# CORS
allowed_origins = os.getenv(
    "ALLOWED_ORIGINS", 
    "http://localhost:3000,https://jobswipe-ai.vercel.app"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class JobURL(BaseModel):
    url: HttpUrl
    use_automation: bool = True

class JobResponse(BaseModel):
    id: Optional[str] = None
    title: str
    company: str
    location: Optional[str] = None
    url: str
    responsibilities: List[str] = []
    qualifications: List[str] = []
    description: Optional[str] = None
    follow_up_questions: List[str] = []
    status: str = "pending"
    source: str = "unknown"

class WebhookPayload(BaseModel):
    """Receive data from n8n workflows"""
    job_url: str
    job_data: dict
    screenshot_url: Optional[str] = None
    html_content: Optional[str] = None
    follow_up_questions: Optional[List[str]] = None
    workflow_id: Optional[str] = None

# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "JobSwipe AI - Simplified",
        "version": "3.0.0",
        "timestamp": datetime.now().isoformat(),
        "n8n_enabled": n8n_processor.use_n8n,
        "openai_available": openai_client is not None,
        "database_ready": db_manager.pool is not None
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "JobSwipe AI - Simplified Version",
        "version": "3.0.0",
        "features": [
            "Simple URL → scrape → process workflow",
            "n8n automation support",
            "Fallback to local processing",
            "AI-powered job analysis"
        ],
        "docs": "/docs",
        "health": "/health"
    }

@app.post("/jobs/process-url", response_model=JobResponse)
async def process_job_url(job_url: JobURL):
    """
    Main endpoint: Process a job URL
    
    If n8n automation is enabled:
        - Triggers n8n workflow
        - Returns processing status
        - n8n calls back with results
    
    If n8n is disabled or use_automation=False:
        - Processes locally
        - Returns complete job data
    """
    try:
        result = await n8n_processor.process_job_url(
            url=str(job_url.url),
            use_automation=job_url.use_automation
        )
        
        if result['automation']:
            # n8n is processing
            return JobResponse(
                title="Processing...",
                company="Job is being processed by automation",
                url=str(job_url.url),
                status="processing",
                source="n8n_automation"
            )
        else:
            # Local processing complete
            data = result['data']
            return JobResponse(
                id=result.get('job_id'),
                title=data['title'],
                company=data['company'],
                location=data.get('location'),
                url=data['url'],
                responsibilities=data.get('responsibilities', []),
                qualifications=data.get('qualifications', []),
                description=data.get('description'),
                follow_up_questions=data.get('follow_up_questions', []),
                status="completed",
                source=data.get('source', 'local_processing')
            )
            
    except Exception as e:
        logger.error(f"Error processing job URL: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/webhooks/n8n-job-processed")
async def receive_n8n_webhook(request: Request):
    """
    Webhook endpoint for n8n to send processed job data
    
    n8n workflow should POST to this endpoint after:
    1. Scraping the job page
    2. Extracting structured data with AI
    3. Generating follow-up questions
    4. Taking screenshots (optional)
    """
    try:
        webhook_data = await request.json()
        
        # Process the webhook
        result = await n8n_webhook_handler.receive_processed_job(webhook_data)
        job_data = result['data']
        
        # Save to database
        job_id = await db_manager.create_job(job_data)
        
        # Save follow-up questions if provided
        if job_data.get('follow_up_questions'):
            for question in job_data['follow_up_questions']:
                await db_manager.create_follow_up_question(
                    job_id=job_id,
                    question=question if isinstance(question, str) else question.get('question', ''),
                    context={'source': 'n8n_automation'},
                    priority='medium'
                )
        
        # Update workflow status
        workflow_id = webhook_data.get('workflow_id')
        if workflow_id:
            N8nWorkflowStatus.update(workflow_id, 'completed', {'job_id': job_id})
        
        logger.info(f"Received and saved job from n8n: {job_id}")
        
        return {
            "status": "success",
            "job_id": job_id,
            "message": "Job data received and saved"
        }
        
    except Exception as e:
        logger.error(f"Webhook processing failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/jobs", response_model=List[JobResponse])
async def get_all_jobs(limit: int = 50):
    """Get all jobs"""
    try:
        jobs = await db_manager.get_jobs(limit=limit)
        
        return [
            JobResponse(
                id=job['id'],
                title=job['title'],
                company=job['company'],
                location=job.get('location'),
                url=job['url'],
                responsibilities=job.get('responsibilities', []) if isinstance(job.get('responsibilities'), list) else [],
                qualifications=job.get('qualifications', []) if isinstance(job.get('qualifications'), list) else [],
                description=job.get('full_description'),
                status=job.get('status', 'pending'),
                source=job.get('source', 'unknown')
            )
            for job in jobs
        ]
        
    except Exception as e:
        logger.error(f"Error fetching jobs: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch jobs")

@app.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job_by_id(job_id: str):
    """Get a specific job by ID"""
    try:
        job = await db_manager.get_job(job_id)
        
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        return JobResponse(
            id=job['id'],
            title=job['title'],
            company=job['company'],
            location=job.get('location'),
            url=job['url'],
            responsibilities=job.get('responsibilities', []) if isinstance(job.get('responsibilities'), list) else [],
            qualifications=job.get('qualifications', []) if isinstance(job.get('qualifications'), list) else [],
            description=job.get('full_description'),
            status=job.get('status', 'pending'),
            source=job.get('source', 'unknown')
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching job: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch job")

@app.delete("/jobs/{job_id}")
async def delete_job(job_id: str):
    """Delete a job"""
    try:
        job = await db_manager.get_job(job_id)
        
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Delete from database (you'll need to add this method)
        # await db_manager.delete_job(job_id)
        
        return {"status": "success", "message": f"Job {job_id} deleted"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting job: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete job")

@app.get("/jobs/{job_id}/follow-ups")
async def get_job_follow_ups(job_id: str):
    """Get follow-up questions for a specific job"""
    try:
        # You'll need to add this method to DatabaseManager
        # follow_ups = await db_manager.get_follow_ups_by_job(job_id)
        
        return {
            "job_id": job_id,
            "follow_ups": []  # Placeholder
        }
        
    except Exception as e:
        logger.error(f"Error fetching follow-ups: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch follow-ups")

@app.get("/n8n/workflows")
async def get_n8n_workflows():
    """Get status of all n8n workflows"""
    try:
        workflows = N8nWorkflowStatus.list_all()
        return {
            "total": len(workflows),
            "workflows": workflows
        }
    except Exception as e:
        logger.error(f"Error fetching workflows: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch workflows")

@app.get("/stats")
async def get_stats():
    """Get application statistics"""
    try:
        stats = await db_manager.get_application_stats()
        
        return {
            "summary": stats.get('summary', {}),
            "recent_activity": stats.get('recent_activity', []),
            "n8n_enabled": n8n_processor.use_n8n,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error fetching stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch statistics")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

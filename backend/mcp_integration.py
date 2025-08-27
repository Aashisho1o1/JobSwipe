"""
Real MCP Integration - Minimal but Effective Implementation
Connects Google Sheets → Job Pipeline → Automated Follow-ups
"""

import asyncio
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
import logging

# Google Sheets API
try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import Flow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False
    print("Google API not available - install google-api-python-client")

# Playwright for screenshots
try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Playwright not available - install playwright")

# Database
from database import DatabaseManager

# Create database manager instance
db_manager = DatabaseManager()

# AI
import openai

logger = logging.getLogger(__name__)

class GoogleSheetsConnector:
    """Real Google Sheets integration for job tracking"""
    
    def __init__(self, credentials_path: str = None):
        self.credentials_path = credentials_path or os.getenv('GOOGLE_CREDENTIALS_PATH')
        self.scopes = ['https://www.googleapis.com/auth/spreadsheets']
        self.service = None
        self.creds = None
        self.available = GOOGLE_AVAILABLE
    
    async def authenticate(self) -> bool:
        """Authenticate with Google Sheets API"""
        if not self.available:
            return False
            
        try:
            if os.path.exists('token.json'):
                self.creds = Credentials.from_authorized_user_file('token.json', self.scopes)
            
            if not self.creds or not self.creds.valid:
                if self.creds and self.creds.expired and self.creds.refresh_token:
                    self.creds.refresh(Request())
                else:
                    if not self.credentials_path:
                        logger.warning("No Google credentials configured")
                        return False
                    
                    flow = Flow.from_client_secrets_file(self.credentials_path, self.scopes)
                    flow.redirect_uri = 'urn:ietf:wg:oauth:2.0:oob'
                    
                    auth_url, _ = flow.authorization_url(prompt='consent')
                    logger.info(f"Auth URL: {auth_url}")
                    return False  # Manual auth needed
                
                with open('token.json', 'w') as token:
                    token.write(self.creds.to_json())
            
            self.service = build('sheets', 'v4', credentials=self.creds)
            return True
            
        except Exception as e:
            logger.error(f"Google Sheets auth failed: {e}")
            return False
    
    async def read_job_urls(self, spreadsheet_id: str, range_name: str = "A:C") -> List[Dict]:
        """Read job URLs from spreadsheet"""
        if not self.service:
            return []
        
        try:
            result = self.service.spreadsheets().values().get(
                spreadsheetId=spreadsheet_id, range=range_name
            ).execute()
            
            values = result.get('values', [])
            jobs = []
            
            for i, row in enumerate(values[1:], 2):  # Skip header
                if len(row) >= 1 and row[0]:  # Has URL
                    jobs.append({
                        'url': row[0],
                        'status': row[1] if len(row) > 1 else 'pending',
                        'notes': row[2] if len(row) > 2 else '',
                        'row_index': i
                    })
            
            return jobs
            
        except Exception as e:
            logger.error(f"Failed to read spreadsheet: {e}")
            return []
    
    async def update_job_status(self, spreadsheet_id: str, row_index: int, status: str, notes: str = ""):
        """Update job status in spreadsheet"""
        if not self.service:
            return False
        
        try:
            values = [[status, notes]]
            body = {'values': values}
            
            result = self.service.spreadsheets().values().update(
                spreadsheetId=spreadsheet_id,
                range=f"B{row_index}:C{row_index}",
                valueInputOption='RAW',
                body=body
            ).execute()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to update spreadsheet: {e}")
            return False

class JobScreenshotService:
    """Capture job page screenshots and full HTML"""
    
    def __init__(self):
        self.available = PLAYWRIGHT_AVAILABLE
    
    async def capture_job_page(self, url: str) -> Dict[str, Any]:
        """Capture screenshot and full HTML of job page"""
        if not self.available:
            return {
                'screenshot': None,
                'html_content': None,
                'title': None,
                'url': url,
                'error': 'Playwright not available'
            }
            
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                
                # Navigate to job page
                await page.goto(url, wait_until='networkidle')
                
                # Wait for dynamic content
                await page.wait_for_timeout(3000)
                
                # Capture screenshot
                screenshot = await page.screenshot(full_page=True)
                
                # Get full HTML
                html_content = await page.content()
                
                # Get page title
                title = await page.title()
                
                await browser.close()
                
                return {
                    'screenshot': screenshot,
                    'html_content': html_content,
                    'title': title,
                    'url': url,
                    'timestamp': datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"Screenshot capture failed for {url}: {e}")
            return {
                'screenshot': None,
                'html_content': None,
                'title': None,
                'url': url,
                'error': str(e)
            }

class AIFollowUpGenerator:
    """Generate smart follow-up questions and actions"""
    
    def __init__(self, openai_api_key: str):
        self.client = openai.AsyncOpenAI(api_key=openai_api_key) if openai_api_key else None
    
    async def generate_follow_ups(self, job_data: Dict) -> List[Dict]:
        """Generate contextual follow-up questions"""
        
        if not self.client:
            return [
                {"question": "What are the main responsibilities?", "category": "general", "priority": "high"},
                {"question": "What is the company culture like?", "category": "culture", "priority": "medium"},
                {"question": "What growth opportunities exist?", "category": "career", "priority": "medium"}
            ]
        
        prompt = f"""
        Analyze this job posting and generate 3 smart follow-up questions that a candidate should research:
        
        Job Title: {job_data.get('title', 'Unknown')}
        Company: {job_data.get('company', 'Unknown')}
        Description: {job_data.get('description', '')[:1000]}...
        
        Generate questions that help the candidate:
        1. Understand the role better
        2. Research the company culture
        3. Prepare for interviews
        
        Return as JSON array with format:
        [
            {{"question": "What specific technologies does this team use?", "category": "technical", "priority": "high"}},
            {{"question": "How does this company measure success?", "category": "culture", "priority": "medium"}}
        ]
        """
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            
            follow_ups = json.loads(response.choices[0].message.content)
            return follow_ups
            
        except Exception as e:
            logger.error(f"AI follow-up generation failed: {e}")
            return [
                {"question": "What are the main responsibilities?", "category": "general", "priority": "high"},
                {"question": "What is the company culture like?", "category": "culture", "priority": "medium"},
                {"question": "What growth opportunities exist?", "category": "career", "priority": "medium"}
            ]

class MCPOrchestrator:
    """Main MCP orchestrator - coordinates all services"""
    
    def __init__(self):
        self.sheets_connector = GoogleSheetsConnector()
        self.screenshot_service = JobScreenshotService()
        self.ai_generator = AIFollowUpGenerator(os.getenv('OPENAI_API_KEY'))
        
        # Configuration
        self.spreadsheet_id = os.getenv('GOOGLE_SPREADSHEET_ID')
        self.processing_enabled = True
    
    async def initialize(self) -> bool:
        """Initialize all services"""
        sheets_ok = await self.sheets_connector.authenticate()
        if not sheets_ok:
            logger.warning("Google Sheets not authenticated - MCP features limited")
        
        logger.info("MCP Orchestrator initialized")
        return True
    
    async def sync_jobs_from_sheets(self) -> int:
        """Sync new jobs from Google Sheets"""
        if not self.spreadsheet_id:
            logger.warning("No spreadsheet ID configured")
            return 0
        
        jobs_from_sheets = await self.sheets_connector.read_job_urls(self.spreadsheet_id)
        processed_count = 0
        
        for job_entry in jobs_from_sheets:
            if job_entry['status'] in ['pending', 'new']:
                # Process this job
                success = await self._process_single_job(job_entry)
                if success:
                    processed_count += 1
                    # Update spreadsheet
                    await self.sheets_connector.update_job_status(
                        self.spreadsheet_id,
                        job_entry['row_index'],
                        'processed',
                        f'Processed at {datetime.now().strftime("%Y-%m-%d %H:%M")}'
                    )
        
        return processed_count
    
    async def _process_single_job(self, job_entry: Dict) -> bool:
        """Process a single job completely"""
        try:
            url = job_entry['url']
            
            # 1. Capture screenshot and HTML
            page_data = await self.screenshot_service.capture_job_page(url)
            
            if page_data.get('error'):
                logger.error(f"Failed to capture {url}: {page_data['error']}")
                return False
            
            # 2. Extract job details
            job_data = await self._extract_job_details(page_data)
            
            # 3. Save to database
            job_id = await self._save_job_to_db(job_data, page_data)
            
            # 4. Generate AI follow-ups
            follow_ups = await self.ai_generator.generate_follow_ups(job_data)
            
            # 5. Save follow-ups
            for follow_up in follow_ups:
                await self._save_follow_up_to_db(job_id, follow_up)
            
            logger.info(f"Successfully processed job: {job_data.get('title', url)}")
            return True
            
        except Exception as e:
            logger.error(f"Job processing failed: {e}")
            return False
    
    async def _extract_job_details(self, page_data: Dict) -> Dict:
        """Extract structured job details from page data"""
        # Use AI to extract structured data
        html_content = page_data.get('html_content', '')
        
        if not self.ai_generator.client:
            return {
                'title': page_data.get('title', 'Unknown Job'),
                'url': page_data['url'],
                'company': 'Unknown Company',
                'description': 'AI extraction not available'
            }
        
        prompt = f"""
        Extract job details from this HTML content:
        
        {html_content[:3000]}...
        
        Return JSON with:
        {{
            "title": "Job Title",
            "company": "Company Name",
            "location": "Location",
            "salary": "Salary Range",
            "description": "Job Description",
            "requirements": ["Requirement 1", "Requirement 2"]
        }}
        """
        
        try:
            response = await self.ai_generator.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            job_details = json.loads(response.choices[0].message.content)
            job_details['url'] = page_data['url']
            return job_details
            
        except Exception as e:
            logger.error(f"Job extraction failed: {e}")
            return {
                'title': page_data.get('title', 'Unknown Job'),
                'url': page_data['url'],
                'company': 'Unknown Company',
                'description': 'Failed to extract'
            }
    
    async def _save_job_to_db(self, job_data: Dict, page_data: Dict) -> str:
        """Save job to database and return job_id"""
        # Use existing db_manager methods
        full_job_data = {
            'url': job_data['url'],
            'title': job_data.get('title'),
            'company': job_data.get('company'),
            'location': job_data.get('location'),
            'description': job_data.get('description'),
            'responsibilities': job_data.get('requirements', []),  # Use requirements as responsibilities
            'qualifications': [],  # Empty for now
            'salary': job_data.get('salary'),
            'job_type': 'full-time',  # Default
            'screenshot_data': page_data.get('screenshot'),
            'html_content': page_data.get('html_content')
        }
        
        job_id = await db_manager.create_job(full_job_data)
        return job_id
    
    async def _save_follow_up_to_db(self, job_id: str, follow_up: Dict):
        """Save follow-up question to database"""
        # Add to follow_up_questions table
        context = {
            'category': follow_up['category'],
            'generated_by': 'mcp_ai'
        }
        await db_manager.create_follow_up_question(
            job_id=job_id,
            question=follow_up['question'],
            context=context,
            priority=follow_up['priority']
        )
    
    async def get_mcp_dashboard_data(self) -> Dict:
        """Get comprehensive MCP dashboard data"""
        try:
            # Get recent jobs
            recent_jobs = await db_manager.get_jobs(limit=10)
            
            # Get follow-ups (if available)
            try:
                pending_followups = await db_manager.get_pending_follow_ups()
                pending_followups = pending_followups[:5]  # Limit to 5
            except:
                pending_followups = []
            
            # Basic stats
            all_jobs = await db_manager.get_jobs(limit=1000)
            today = datetime.now().date()
            jobs_today = len([j for j in all_jobs if j['created_at'].date() == today])
            
            return {
                'recent_jobs': recent_jobs,
                'pending_followups': pending_followups,
                'stats': {
                    'total_jobs': len(all_jobs),
                    'jobs_today': jobs_today,
                    'pending_followups': len(pending_followups)
                },
                'last_sync': datetime.now().isoformat(),
                'mcp_status': 'active' if self.processing_enabled else 'inactive'
            }
            
        except Exception as e:
            logger.error(f"Dashboard data failed: {e}")
            return {
                'recent_jobs': [],
                'pending_followups': [],
                'stats': {'total_jobs': 0, 'jobs_today': 0, 'pending_followups': 0},
                'last_sync': datetime.now().isoformat(),
                'mcp_status': 'error'
            }

# Global instance
mcp_orchestrator = None

async def get_mcp_orchestrator() -> MCPOrchestrator:
    """Get or create MCP orchestrator instance"""
    global mcp_orchestrator
    
    if not mcp_orchestrator:
        mcp_orchestrator = MCPOrchestrator()
        await mcp_orchestrator.initialize()
    
    return mcp_orchestrator

# Legacy compatibility for existing code
class MCPSpreadsheetTracker:
    """Legacy wrapper for backward compatibility"""
    
    def __init__(self):
        self.mcp = None
    
    async def get_tracked_jobs(self) -> List[Dict]:
        if not self.mcp:
            self.mcp = await get_mcp_orchestrator()
        
        data = await self.mcp.get_mcp_dashboard_data()
        return data['recent_jobs']
    
    async def get_application_updates(self) -> List[Dict]:
        if not self.mcp:
            self.mcp = await get_mcp_orchestrator()
        
        data = await self.mcp.get_mcp_dashboard_data()
        return data['pending_followups']
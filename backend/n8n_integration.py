"""
n8n Integration Module - Simple Job Processing Pipeline
Replaces expensive Zapier with free n8n automation
"""
import os
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from fastapi import HTTPException

logger = logging.getLogger(__name__)

class N8nWebhookHandler:
    """
    Handle webhooks from n8n workflows
    """
    
    def __init__(self):
        self.n8n_webhook_url = os.getenv('N8N_WEBHOOK_URL', '')
        self.n8n_api_key = os.getenv('N8N_API_KEY', '')
        self.available = bool(self.n8n_webhook_url)
        
        if not self.available:
            logger.warning("n8n webhook URL not configured - automation features limited")
    
    async def trigger_job_processing(self, job_url: str, metadata: Dict = None) -> Dict:
        """
        Trigger n8n workflow to process a job URL
        
        n8n workflow will:
        1. Scrape the job page
        2. Extract structured data
        3. Generate follow-up questions
        4. Store to Google Sheets
        5. Send notifications
        """
        if not self.available:
            return {
                'status': 'disabled',
                'message': 'n8n integration not configured'
            }
        
        try:
            import httpx
            
            payload = {
                'job_url': job_url,
                'timestamp': datetime.now().isoformat(),
                'metadata': metadata or {},
                'source': 'jobswipe_api'
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.n8n_webhook_url,
                    json=payload,
                    headers={
                        'Content-Type': 'application/json',
                        'X-API-Key': self.n8n_api_key
                    } if self.n8n_api_key else {'Content-Type': 'application/json'},
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return {
                        'status': 'success',
                        'message': 'Job processing triggered in n8n',
                        'data': response.json()
                    }
                else:
                    logger.error(f"n8n webhook failed: {response.status_code}")
                    return {
                        'status': 'error',
                        'message': f'n8n returned status {response.status_code}'
                    }
                    
        except Exception as e:
            logger.error(f"n8n trigger failed: {e}")
            return {
                'status': 'error',
                'message': str(e)
            }
    
    async def receive_processed_job(self, webhook_data: Dict) -> Dict:
        """
        Receive processed job data from n8n workflow
        This endpoint is called by n8n after processing
        """
        try:
            # Validate webhook data
            required_fields = ['job_url', 'job_data']
            if not all(field in webhook_data for field in required_fields):
                raise ValueError("Missing required fields in webhook data")
            
            job_data = webhook_data['job_data']
            
            # Extract and structure the data
            processed_data = {
                'url': webhook_data['job_url'],
                'title': job_data.get('title', 'Unknown'),
                'company': job_data.get('company', 'Unknown'),
                'location': job_data.get('location', ''),
                'description': job_data.get('description', ''),
                'salary': job_data.get('salary'),
                'job_type': job_data.get('job_type', 'full-time'),
                'responsibilities': job_data.get('responsibilities', []),
                'qualifications': job_data.get('qualifications', []),
                'screenshot_url': webhook_data.get('screenshot_url'),
                'html_content': webhook_data.get('html_content'),
                'follow_up_questions': webhook_data.get('follow_up_questions', []),
                'processed_at': datetime.now().isoformat(),
                'source': 'n8n_automation'
            }
            
            return {
                'status': 'received',
                'data': processed_data
            }
            
        except Exception as e:
            logger.error(f"Failed to receive n8n webhook: {e}")
            raise HTTPException(status_code=400, detail=str(e))


class N8nJobProcessor:
    """
    Simple job processor that works with or without n8n
    Falls back to basic scraping if n8n is unavailable
    """
    
    def __init__(self, db_manager, openai_client=None):
        self.db_manager = db_manager
        self.openai_client = openai_client
        self.n8n_handler = N8nWebhookHandler()
        self.use_n8n = self.n8n_handler.available
    
    async def process_job_url(self, url: str, use_automation: bool = True) -> Dict:
        """
        Process a job URL - with or without n8n automation
        
        If n8n is available and use_automation=True:
            - Triggers n8n workflow
            - Returns immediately
            - n8n handles scraping, AI processing, storage
        
        If n8n unavailable or use_automation=False:
            - Falls back to local processing
            - Uses basic scraping + AI
        """
        
        if self.use_n8n and use_automation:
            # Trigger n8n workflow
            result = await self.n8n_handler.trigger_job_processing(
                job_url=url,
                metadata={'user_initiated': True}
            )
            
            if result['status'] == 'success':
                return {
                    'status': 'processing',
                    'message': 'Job processing started via n8n automation',
                    'automation': True,
                    'url': url
                }
        
        # Fallback to local processing
        return await self._process_locally(url)
    
    async def _process_locally(self, url: str) -> Dict:
        """
        Fallback local processing without n8n
        Basic scraping + AI summarization
        """
        from bs4 import BeautifulSoup
        import requests
        
        try:
            # Basic web scraping
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract basic info
            title = self._extract_title(soup)
            company = self._extract_company(soup)
            description = self._extract_description(soup)
            
            # AI summarization if available
            if self.openai_client:
                summary = await self._ai_summarize({
                    'title': title,
                    'company': company,
                    'description': description,
                    'url': url
                })
            else:
                summary = {
                    'responsibilities': ['Review full job description'],
                    'qualifications': ['See original posting'],
                    'follow_up_questions': []
                }
            
            job_data = {
                'url': url,
                'title': title,
                'company': company,
                'location': '',
                'description': description,
                'responsibilities': summary['responsibilities'],
                'qualifications': summary['qualifications'],
                'follow_up_questions': summary.get('follow_up_questions', []),
                'processed_at': datetime.now().isoformat(),
                'source': 'local_processing'
            }
            
            # Save to database
            job_id = await self.db_manager.create_job(job_data)
            
            return {
                'status': 'completed',
                'job_id': job_id,
                'data': job_data,
                'automation': False
            }
            
        except Exception as e:
            logger.error(f"Local processing failed for {url}: {e}")
            raise HTTPException(status_code=400, detail=f"Failed to process job: {str(e)}")
    
    def _extract_title(self, soup) -> str:
        """Extract job title from HTML"""
        title_elem = soup.find('h1') or soup.find('title')
        return title_elem.get_text().strip() if title_elem else "Unknown Job"
    
    def _extract_company(self, soup) -> str:
        """Extract company name from HTML"""
        # Try common patterns
        company_elem = (
            soup.find('span', class_='company') or
            soup.find('div', class_='company') or
            soup.find('a', class_='company')
        )
        return company_elem.get_text().strip() if company_elem else "Unknown Company"
    
    def _extract_description(self, soup) -> str:
        """Extract job description from HTML"""
        desc_elem = (
            soup.find('div', class_='description') or
            soup.find('div', id='description') or
            soup.find('div', class_='job-description')
        )
        
        if desc_elem:
            return desc_elem.get_text().strip()
        
        # Fallback: get largest text block
        all_divs = soup.find_all('div')
        if all_divs:
            return max(all_divs, key=lambda x: len(x.get_text())).get_text().strip()
        
        return "Description not available"
    
    async def _ai_summarize(self, job_data: Dict) -> Dict:
        """Use AI to summarize job details"""
        prompt = f"""
        Extract key information from this job posting:
        
        Title: {job_data['title']}
        Company: {job_data['company']}
        Description: {job_data['description'][:1500]}...
        
        Return JSON with:
        {{
            "responsibilities": ["3-4 key responsibilities"],
            "qualifications": ["3-4 essential qualifications"],
            "follow_up_questions": ["2-3 research questions for the candidate"]
        }}
        """
        
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=600
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            logger.error(f"AI summarization failed: {e}")
            return {
                'responsibilities': ['Review job requirements'],
                'qualifications': ['See original posting'],
                'follow_up_questions': []
            }


# Simple status tracking for n8n workflows
class N8nWorkflowStatus:
    """Track status of n8n workflows"""
    
    _workflows = {}
    
    @classmethod
    def register(cls, workflow_id: str, job_url: str):
        cls._workflows[workflow_id] = {
            'job_url': job_url,
            'status': 'pending',
            'started_at': datetime.now().isoformat(),
            'completed_at': None
        }
    
    @classmethod
    def update(cls, workflow_id: str, status: str, data: Dict = None):
        if workflow_id in cls._workflows:
            cls._workflows[workflow_id]['status'] = status
            if status in ['completed', 'failed']:
                cls._workflows[workflow_id]['completed_at'] = datetime.now().isoformat()
            if data:
                cls._workflows[workflow_id]['data'] = data
    
    @classmethod
    def get(cls, workflow_id: str) -> Optional[Dict]:
        return cls._workflows.get(workflow_id)
    
    @classmethod
    def list_all(cls) -> List[Dict]:
        return list(cls._workflows.values())

import json
import asyncio
from typing import List, Dict, Any
from datetime import datetime
from database import db_manager

class MCPSpreadsheetTracker:
    """MCP integration for job tracking in spreadsheets - PostgreSQL Edition"""
    
    def __init__(self):
        # Use the shared PostgreSQL database manager
        pass
    
    async def get_job_data_for_export(self) -> List[Dict[str, Any]]:
        """Get all job data formatted for spreadsheet export"""
        jobs = await db_manager.get_jobs(limit=1000)  # Get all jobs
        
        jobs_data = []
        for job in jobs:
            responsibilities = json.loads(job['responsibilities']) if job['responsibilities'] else []
            qualifications = json.loads(job['qualifications']) if job['qualifications'] else []
            
            job_data = {
                "Job ID": job['id'],
                "Title": job['title'],
                "Company": job['company'],
                "Location": job['location'] or "",
                "URL": job['url'],
                "Key Responsibilities": "; ".join(responsibilities),
                "Key Qualifications": "; ".join(qualifications),
                "Salary": job.get('salary', "") or "",
                "Job Type": job.get('job_type', "") or "",
                "Status": job['status'],
                "Date Added": job['created_at'],
                "AI Confidence": job.get('ai_confidence_score', 0.0),
                "Applied Date": "",
                "Follow-up Date": "",
                "Interview Date": "",
                "Response Status": "",
                "Notes": ""
            }
            jobs_data.append(job_data)
        
        return jobs_data
    
    async def get_shortlisted_jobs(self) -> List[Dict[str, Any]]:
        """Get shortlisted jobs for application tracking"""
        jobs = await db_manager.get_jobs(status="shortlisted")
        
        shortlisted_jobs = []
        for job in jobs:
            job_data = {
                "Job ID": job['id'],
                "Title": job['title'],
                "Company": job['company'],
                "Location": job['location'] or "",
                "URL": job['url'],
                "Status": job['status'],
                "Date Added": job['created_at'],
                "Priority": "High",
                "Application Deadline": "",
                "Application Status": "To Apply",
                "Notes": ""
            }
            shortlisted_jobs.append(job_data)
        
        return shortlisted_jobs
    
    async def update_application_status(self, job_id: str, status: str, notes: str = ""):
        """Update application status for a job"""
        # Update the job status using db_manager
        await db_manager.update_job_status(job_id, status)
        
        # Update application tracking with notes
        await db_manager.update_application_status(job_id, status, notes)
    
    async def generate_application_report(self) -> Dict[str, Any]:
        """Generate application progress report"""
        # Use the enhanced stats from db_manager
        stats = await db_manager.get_application_stats()
        
        return {
            "summary": stats.get("summary", {}),
            "recent_activity": stats.get("recent_activity", []),
            "ml_insights": {
                "preferences_learned": len(await db_manager.get_user_preferences()),
                "interaction_patterns": await db_manager.get_interaction_patterns()
            }
        }

# Example MCP functions for spreadsheet integration - Now PostgreSQL powered
async def export_to_google_sheets(spreadsheet_id: str, sheet_name: str = "Job Tracker"):
    """Export job data to Google Sheets via MCP"""
    tracker = MCPSpreadsheetTracker()
    jobs_data = await tracker.get_job_data_for_export()
    
    # This would use the MCP Google Sheets integration
    # For now, return the data structure
    return {
        "action": "update_google_sheet",
        "spreadsheet_id": spreadsheet_id,
        "sheet_name": sheet_name,
        "data": jobs_data,
        "headers": list(jobs_data[0].keys()) if jobs_data else []
    }

async def export_to_excel(file_path: str = "job_tracker.xlsx"):
    """Export job data to Excel file via MCP"""
    tracker = MCPSpreadsheetTracker()
    jobs_data = await tracker.get_job_data_for_export()
    shortlisted_jobs = await tracker.get_shortlisted_jobs()
    
    # This would use the MCP Excel integration
    return {
        "action": "create_excel_file",
        "file_path": file_path,
        "sheets": {
            "All Jobs": jobs_data,
            "Shortlisted": shortlisted_jobs
        }
    }

async def send_application_reminder(job_id: str, reminder_type: str = "deadline"):
    """Send application reminder via MCP email integration"""
    job = await db_manager.get_job(job_id)
    
    if not job:
        return {"error": "Job not found"}
    
    reminder_message = {
        "deadline": f"⏰ Application deadline approaching for {job['title']} at {job['company']}",
        "follow_up": f"📝 Time to follow up on your application to {job['company']}",
        "interview": f"🎯 Interview preparation reminder for {job['title']} position"
    }
    
    return {
        "action": "send_notification",
        "type": "email",
        "subject": f"JobSwipe AI Reminder: {job['title']} at {job['company']}",
        "message": reminder_message.get(reminder_type, reminder_message["deadline"]),
        "job_url": job['url'],
        "priority": "high" if reminder_type == "deadline" else "normal"
    }
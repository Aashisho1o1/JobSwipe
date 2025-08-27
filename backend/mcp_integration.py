import sqlite3
import json
from typing import List, Dict, Any
from datetime import datetime

class MCPSpreadsheetTracker:
    """MCP integration for job tracking in spreadsheets"""
    
    def __init__(self, db_path: str = "jobs.db"):
        self.db_path = db_path
    
    def get_job_data_for_export(self) -> List[Dict[str, Any]]:
        """Get all job data formatted for spreadsheet export"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, title, company, location, url, responsibilities, 
                   qualifications, salary, job_type, status, created_at
            FROM jobs 
            ORDER BY created_at DESC
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        jobs_data = []
        for row in rows:
            job_data = {
                "Job ID": row[0],
                "Title": row[1],
                "Company": row[2],
                "Location": row[3],
                "URL": row[4],
                "Key Responsibilities": "; ".join(json.loads(row[5])) if row[5] else "",
                "Key Qualifications": "; ".join(json.loads(row[6])) if row[6] else "",
                "Salary": row[7] or "",
                "Job Type": row[8] or "",
                "Status": row[9],
                "Date Added": row[10],
                "Applied Date": "",
                "Follow-up Date": "",
                "Interview Date": "",
                "Response Status": "",
                "Notes": ""
            }
            jobs_data.append(job_data)
        
        return jobs_data
    
    def get_shortlisted_jobs(self) -> List[Dict[str, Any]]:
        """Get shortlisted jobs for application tracking"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, title, company, location, url, status, created_at
            FROM jobs 
            WHERE status = 'shortlisted'
            ORDER BY created_at DESC
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        shortlisted_jobs = []
        for row in rows:
            job_data = {
                "Job ID": row[0],
                "Title": row[1],
                "Company": row[2],
                "Location": row[3],
                "URL": row[4],
                "Status": row[5],
                "Date Added": row[6],
                "Priority": "High",
                "Application Deadline": "",
                "Application Status": "To Apply",
                "Notes": ""
            }
            shortlisted_jobs.append(job_data)
        
        return shortlisted_jobs
    
    def update_application_status(self, job_id: str, status: str, notes: str = ""):
        """Update application status for a job"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Update the job status in the database
        cursor.execute('''
            UPDATE jobs 
            SET status = ?
            WHERE id = ?
        ''', (status, job_id))
        
        # You could also create an applications table for more detailed tracking
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS application_tracking (
                job_id TEXT,
                status TEXT,
                notes TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (job_id) REFERENCES jobs (id)
            )
        ''')
        
        cursor.execute('''
            INSERT INTO application_tracking (job_id, status, notes)
            VALUES (?, ?, ?)
        ''', (job_id, status, notes))
        
        conn.commit()
        conn.close()
    
    def generate_application_report(self) -> Dict[str, Any]:
        """Generate application progress report"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get summary statistics
        cursor.execute('''
            SELECT status, COUNT(*) as count
            FROM jobs
            GROUP BY status
        ''')
        
        status_counts = dict(cursor.fetchall())
        
        # Get recent activity
        cursor.execute('''
            SELECT title, company, status, created_at
            FROM jobs
            WHERE created_at >= datetime('now', '-7 days')
            ORDER BY created_at DESC
            LIMIT 10
        ''')
        
        recent_activity = cursor.fetchall()
        conn.close()
        
        return {
            "summary": {
                "total_jobs": sum(status_counts.values()),
                "shortlisted": status_counts.get("shortlisted", 0),
                "applied": status_counts.get("applying", 0),
                "dismissed": status_counts.get("dismissed", 0)
            },
            "recent_activity": [
                {
                    "title": row[0],
                    "company": row[1],
                    "status": row[2],
                    "date": row[3]
                }
                for row in recent_activity
            ]
        }

# Example MCP functions for spreadsheet integration
def export_to_google_sheets(spreadsheet_id: str, sheet_name: str = "Job Tracker"):
    """Export job data to Google Sheets via MCP"""
    tracker = MCPSpreadsheetTracker()
    jobs_data = tracker.get_job_data_for_export()
    
    # This would use the MCP Google Sheets integration
    # For now, return the data structure
    return {
        "action": "update_google_sheet",
        "spreadsheet_id": spreadsheet_id,
        "sheet_name": sheet_name,
        "data": jobs_data,
        "headers": list(jobs_data[0].keys()) if jobs_data else []
    }

def export_to_excel(file_path: str = "job_tracker.xlsx"):
    """Export job data to Excel file via MCP"""
    tracker = MCPSpreadsheetTracker()
    jobs_data = tracker.get_job_data_for_export()
    
    # This would use the MCP Excel integration
    return {
        "action": "create_excel_file",
        "file_path": file_path,
        "sheets": {
            "All Jobs": jobs_data,
            "Shortlisted": tracker.get_shortlisted_jobs()
        }
    }

def send_application_reminder(job_id: str, reminder_type: str = "deadline"):
    """Send application reminder via MCP email integration"""
    tracker = MCPSpreadsheetTracker()
    
    conn = sqlite3.connect(tracker.db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM jobs WHERE id = ?', (job_id,))
    job = cursor.fetchone()
    conn.close()
    
    if not job:
        return {"error": "Job not found"}
    
    reminder_message = {
        "deadline": f"⏰ Application deadline approaching for {job[1]} at {job[2]}",
        "follow_up": f"📝 Time to follow up on your application to {job[2]}",
        "interview": f"🎯 Interview preparation reminder for {job[1]} position"
    }
    
    return {
        "action": "send_notification",
        "type": "email",
        "subject": f"JobSwipe AI Reminder: {job[1]} at {job[2]}",
        "message": reminder_message.get(reminder_type, reminder_message["deadline"]),
        "job_url": job[4],
        "priority": "high" if reminder_type == "deadline" else "normal"
    }
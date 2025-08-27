"""
Database module with PostgreSQL support for Railway deployment
Clean, production-ready with proper connection management
"""

import asyncpg
import json
import os
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from contextlib import asynccontextmanager
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
        self.database_url = os.getenv("DATABASE_URL") or os.getenv("RAILWAY_DATABASE_URL")
        
        if not self.database_url:
            # Fallback to component URL building for Railway
            host = os.getenv("PGHOST", "localhost")
            port = os.getenv("PGPORT", "5432")
            user = os.getenv("PGUSER", "postgres") 
            password = os.getenv("PGPASSWORD", "")
            database = os.getenv("PGDATABASE", "jobswipe")
            
            self.database_url = f"postgresql://{user}:{password}@{host}:{port}/{database}"

    async def initialize(self):
        """Initialize database connection pool and create tables"""
        try:
            self.pool = await asyncpg.create_pool(
                self.database_url,
                min_size=2,
                max_size=10,
                command_timeout=60
            )
            await self.create_tables()
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            raise

    async def close(self):
        """Close database connection pool"""
        if self.pool:
            await self.pool.close()

    @asynccontextmanager
    async def get_connection(self):
        """Get database connection from pool"""
        async with self.pool.acquire() as conn:
            yield conn

    async def create_tables(self):
        """Create all necessary tables"""
        async with self.get_connection() as conn:
            # Jobs table with enhanced tracking
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    company TEXT NOT NULL,
                    location TEXT,
                    url TEXT NOT NULL,
                    responsibilities JSONB,
                    qualifications JSONB,
                    full_description TEXT,
                    salary TEXT,
                    job_type TEXT,
                    status TEXT DEFAULT 'pending',
                    ai_confidence_score FLOAT,
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW()
                )
            """)

            # Application tracking table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS applications (
                    id SERIAL PRIMARY KEY,
                    job_id TEXT REFERENCES jobs(id),
                    status TEXT NOT NULL,
                    applied_date TIMESTAMP,
                    deadline_date TIMESTAMP,
                    follow_up_date TIMESTAMP,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT NOW(),
                    updated_at TIMESTAMP DEFAULT NOW()
                )
            """)

            # Follow-up questions table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS follow_up_questions (
                    id SERIAL PRIMARY KEY,
                    job_id TEXT REFERENCES jobs(id),
                    question TEXT NOT NULL,
                    context JSONB,
                    priority TEXT DEFAULT 'medium',
                    status TEXT DEFAULT 'pending',
                    response TEXT,
                    created_at TIMESTAMP DEFAULT NOW(),
                    resolved_at TIMESTAMP
                )
            """)

            # User feedback and learning table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS user_feedback (
                    id SERIAL PRIMARY KEY,
                    job_id TEXT REFERENCES jobs(id),
                    action TEXT NOT NULL,
                    feedback_data JSONB,
                    timestamp TIMESTAMP DEFAULT NOW()
                )
            """)

    # Job CRUD Operations
    async def create_job(self, job_data: Dict[str, Any]) -> str:
        """Create a new job record"""
        async with self.get_connection() as conn:
            job_id = f"job_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            await conn.execute("""
                INSERT INTO jobs (
                    id, title, company, location, url, responsibilities, 
                    qualifications, full_description, salary, job_type, ai_confidence_score
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
            """, 
                job_id,
                job_data['title'],
                job_data['company'], 
                job_data.get('location'),
                job_data['url'],
                json.dumps(job_data.get('responsibilities', [])),
                json.dumps(job_data.get('qualifications', [])),
                job_data.get('full_description'),
                job_data.get('salary'),
                job_data.get('job_type'),
                job_data.get('ai_confidence_score', 0.8)
            )
            
            return job_id

    async def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get a single job by ID"""
        async with self.get_connection() as conn:
            row = await conn.fetchrow("SELECT * FROM jobs WHERE id = $1", job_id)
            return dict(row) if row else None

    async def get_jobs(self, status: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        """Get jobs with optional status filter"""
        async with self.get_connection() as conn:
            if status:
                rows = await conn.fetch(
                    "SELECT * FROM jobs WHERE status = $1 ORDER BY created_at DESC LIMIT $2",
                    status, limit
                )
            else:
                rows = await conn.fetch(
                    "SELECT * FROM jobs ORDER BY created_at DESC LIMIT $1", 
                    limit
                )
            
            return [dict(row) for row in rows]

    async def update_job_status(self, job_id: str, status: str) -> bool:
        """Update job status"""
        async with self.get_connection() as conn:
            result = await conn.execute(
                "UPDATE jobs SET status = $1, updated_at = NOW() WHERE id = $2",
                status, job_id
            )
            return result != "UPDATE 0"

    async def record_user_feedback(self, job_id: str, action: str, feedback_data: Dict[str, Any]):
        """Record user feedback for ML learning"""
        async with self.get_connection() as conn:
            await conn.execute("""
                INSERT INTO user_feedback (job_id, action, feedback_data)
                VALUES ($1, $2, $3)
            """, job_id, action, json.dumps(feedback_data))

    # Application tracking
    async def create_application(self, job_id: str, deadline: Optional[datetime] = None) -> int:
        """Create application record"""
        async with self.get_connection() as conn:
            app_id = await conn.fetchval("""
                INSERT INTO applications (job_id, status, deadline_date)
                VALUES ($1, 'to_apply', $2)
                RETURNING id
            """, job_id, deadline)
            return app_id

    async def update_application_status(self, job_id: str, status: str, notes: str = ""):
        """Update application status"""
        async with self.get_connection() as conn:
            await conn.execute("""
                UPDATE applications 
                SET status = $1, notes = $2, updated_at = NOW()
                WHERE job_id = $3
            """, status, notes, job_id)

    # Follow-up questions
    async def create_follow_up_question(self, job_id: str, question: str, 
                                      context: Dict[str, Any], priority: str = "medium"):
        """Create a follow-up question"""
        async with self.get_connection() as conn:
            await conn.execute("""
                INSERT INTO follow_up_questions (job_id, question, context, priority)
                VALUES ($1, $2, $3, $4)
            """, job_id, question, json.dumps(context), priority)

    async def get_pending_follow_ups(self) -> List[Dict[str, Any]]:
        """Get pending follow-up questions"""
        async with self.get_connection() as conn:
            rows = await conn.fetch("""
                SELECT fq.*, j.title, j.company 
                FROM follow_up_questions fq
                JOIN jobs j ON fq.job_id = j.id
                WHERE fq.status = 'pending'
                ORDER BY 
                    CASE fq.priority 
                        WHEN 'high' THEN 1 
                        WHEN 'medium' THEN 2 
                        ELSE 3 
                    END,
                    fq.created_at
            """)
            return [dict(row) for row in rows]

    async def resolve_follow_up(self, question_id: int, response: str):
        """Resolve a follow-up question"""
        async with self.get_connection() as conn:
            await conn.execute("""
                UPDATE follow_up_questions 
                SET status = 'resolved', response = $1, resolved_at = NOW()
                WHERE id = $2
            """, response, question_id)

    # Analytics and insights
    async def get_application_stats(self) -> Dict[str, Any]:
        """Get application statistics"""
        async with self.get_connection() as conn:
            stats = await conn.fetchrow("""
                SELECT 
                    COUNT(*) as total_jobs,
                    COUNT(*) FILTER (WHERE status = 'shortlisted') as shortlisted,
                    COUNT(*) FILTER (WHERE status = 'applied') as applied,
                    COUNT(*) FILTER (WHERE status = 'dismissed') as dismissed,
                    AVG(ai_confidence_score) as avg_confidence
                FROM jobs
            """)
            
            recent_activity = await conn.fetch("""
                SELECT title, company, status, created_at
                FROM jobs
                WHERE created_at >= NOW() - INTERVAL '7 days'
                ORDER BY created_at DESC
                LIMIT 10
            """)
            
            return {
                "summary": dict(stats),
                "recent_activity": [dict(row) for row in recent_activity]
            }

# Global database manager instance
db_manager = DatabaseManager()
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
                    screenshot_data BYTEA,
                    html_content TEXT,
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

            # ML features table for preference learning
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS ml_features (
                    id SERIAL PRIMARY KEY,
                    job_id TEXT REFERENCES jobs(id),
                    feature_name TEXT NOT NULL,
                    feature_value FLOAT,
                    feature_text TEXT,
                    extraction_method TEXT DEFAULT 'ai_analysis',
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)

            # User preferences with confidence scores
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS user_preferences (
                    id SERIAL PRIMARY KEY,
                    preference_type TEXT NOT NULL,
                    preference_value TEXT NOT NULL,
                    weight FLOAT DEFAULT 1.0,
                    confidence_score FLOAT DEFAULT 0.5,
                    source TEXT DEFAULT 'user_action',
                    updated_at TIMESTAMP DEFAULT NOW(),
                    UNIQUE(preference_type, preference_value)
                )
            """)

            # User sessions for engagement tracking
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS user_sessions (
                    id SERIAL PRIMARY KEY,
                    session_start TIMESTAMP DEFAULT NOW(),
                    session_end TIMESTAMP,
                    jobs_viewed INTEGER DEFAULT 0,
                    jobs_swiped_right INTEGER DEFAULT 0,
                    jobs_swiped_left INTEGER DEFAULT 0,
                    jobs_applied INTEGER DEFAULT 0,
                    questions_answered INTEGER DEFAULT 0
                )
            """)

            # Create indexes for better performance
            await conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
                CREATE INDEX IF NOT EXISTS idx_jobs_ai_confidence ON jobs(ai_confidence_score DESC);
                CREATE INDEX IF NOT EXISTS idx_user_feedback_job_action ON user_feedback(job_id, action);
                CREATE INDEX IF NOT EXISTS idx_ml_features_job_name ON ml_features(job_id, feature_name);
                CREATE INDEX IF NOT EXISTS idx_user_preferences_type ON user_preferences(preference_type);
            """)

    # Job CRUD Operations
    async def create_job(self, job_data: Dict[str, Any]) -> str:
        """Create a new job record"""
        async with self.get_connection() as conn:
            job_id = f"job_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            await conn.execute("""
                INSERT INTO jobs (
                    id, title, company, location, url, responsibilities, 
                    qualifications, full_description, salary, job_type, ai_confidence_score,
                    screenshot_data, html_content
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13)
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
                job_data.get('ai_confidence_score', 0.8),
                job_data.get('screenshot_data'),
                job_data.get('html_content')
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

    # ML and Preference Learning Methods
    async def store_ml_features(self, job_id: str, features: Dict[str, Any]):
        """Store ML features for a job"""
        async with self.get_connection() as conn:
            for feature_name, feature_data in features.items():
                if isinstance(feature_data, dict):
                    value = feature_data.get('value')
                    text = feature_data.get('text')
                    method = feature_data.get('method', 'ai_analysis')
                else:
                    value = feature_data if isinstance(feature_data, (int, float)) else None
                    text = str(feature_data) if not isinstance(feature_data, (int, float)) else None
                    method = 'direct'
                
                await conn.execute("""
                    INSERT INTO ml_features (job_id, feature_name, feature_value, feature_text, extraction_method)
                    VALUES ($1, $2, $3, $4, $5)
                """, job_id, feature_name, value, text, method)

    async def update_user_preference(self, preference_type: str, preference_value: str, 
                                   weight: float = 1.0, confidence: float = 0.5, source: str = 'user_action'):
        """Update or insert user preference with ML confidence scoring"""
        async with self.get_connection() as conn:
            await conn.execute("""
                INSERT INTO user_preferences (preference_type, preference_value, weight, confidence_score, source)
                VALUES ($1, $2, $3, $4, $5)
                ON CONFLICT (preference_type, preference_value)
                DO UPDATE SET 
                    weight = (user_preferences.weight * 0.7 + $3 * 0.3),
                    confidence_score = GREATEST(user_preferences.confidence_score, $4),
                    source = $5,
                    updated_at = NOW()
            """, preference_type, preference_value, weight, confidence, source)

    async def get_user_preferences(self, min_confidence: float = 0.3) -> List[Dict[str, Any]]:
        """Get user preferences with confidence threshold"""
        async with self.get_connection() as conn:
            rows = await conn.fetch("""
                SELECT * FROM user_preferences 
                WHERE confidence_score >= $1
                ORDER BY weight DESC, confidence_score DESC
            """, min_confidence)
            return [dict(row) for row in rows]

    async def get_interaction_patterns(self, days: int = 30) -> Dict[str, Any]:
        """Analyze user interaction patterns for ML insights"""
        async with self.get_connection() as conn:
            patterns = await conn.fetchrow("""
                SELECT 
                    COUNT(*) as total_interactions,
                    COUNT(CASE WHEN action = 'swipe_right' THEN 1 END) as swipes_right,
                    COUNT(CASE WHEN action = 'swipe_left' THEN 1 END) as swipes_left,
                    COUNT(CASE WHEN action = 'apply' THEN 1 END) as applications,
                    AVG(CASE WHEN action = 'swipe_right' THEN 
                        (feedback_data->>'time_spent')::float ELSE NULL END) as avg_time_positive
                FROM user_feedback 
                WHERE timestamp > NOW() - INTERVAL '{} days'
            """.format(days))
            
            return dict(patterns) if patterns else {}

    async def get_ml_insights(self, job_id: str) -> Dict[str, Any]:
        """Get ML features and insights for a specific job"""
        async with self.get_connection() as conn:
            features = await conn.fetch("""
                SELECT feature_name, feature_value, feature_text, extraction_method
                FROM ml_features
                WHERE job_id = $1
            """, job_id)
            
            user_prefs = await self.get_user_preferences()
            
            return {
                'features': [dict(row) for row in features],
                'user_preferences': user_prefs,
                'match_indicators': self._calculate_match_score(features, user_prefs)
            }

    def _calculate_match_score(self, features: List[Dict], preferences: List[Dict]) -> Dict[str, Any]:
        """Calculate match score based on features and preferences"""
        if not features or not preferences:
            return {'score': 0.5, 'reasoning': 'Insufficient data for matching'}
        
        # Simple matching algorithm - can be enhanced with ML model
        total_weight = 0
        weighted_score = 0
        matches = []
        
        for pref in preferences:
            pref_type = pref['preference_type']
            pref_value = pref['preference_value'].lower()
            pref_weight = pref['weight']
            
            for feature in features:
                feature_name = feature['feature_name']
                feature_text = (feature['feature_text'] or '').lower()
                
                if (pref_type in feature_name.lower() or 
                    pref_value in feature_text):
                    total_weight += pref_weight
                    weighted_score += pref_weight * pref['confidence_score']
                    matches.append({
                        'preference': pref_type,
                        'feature': feature_name,
                        'confidence': pref['confidence_score']
                    })
        
        final_score = (weighted_score / total_weight) if total_weight > 0 else 0.5
        
        return {
            'score': round(final_score, 3),
            'matches': matches,
            'reasoning': f'Matched {len(matches)} preferences with {total_weight:.1f} total weight'
        }

    async def start_user_session(self) -> int:
        """Start a new user session and return session ID"""
        async with self.get_connection() as conn:
            session_id = await conn.fetchval("""
                INSERT INTO user_sessions (session_start)
                VALUES (NOW())
                RETURNING id
            """)
            return session_id

    async def update_session_stats(self, session_id: int, **stats):
        """Update session statistics"""
        async with self.get_connection() as conn:
            updates = []
            values = [session_id]
            
            for stat_name, stat_value in stats.items():
                if stat_name in ['jobs_viewed', 'jobs_swiped_right', 'jobs_swiped_left', 'jobs_applied', 'questions_answered']:
                    updates.append(f"{stat_name} = ${len(values) + 1}")
                    values.append(stat_value)
            
            if updates:
                query = f"""
                    UPDATE user_sessions 
                    SET {', '.join(updates)}, session_end = NOW()
                    WHERE id = $1
                """
                await conn.execute(query, *values)

# Database manager should be instantiated where needed
# Global instance removed for proper dependency injection
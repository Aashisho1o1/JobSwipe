"""
Intelligent Follow-up System
Acts as your personal job application mentor with smart questions and guidance
"""

import asyncio
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import openai
from database import db_manager
import logging

logger = logging.getLogger(__name__)

class FollowUpManager:
    """Manages intelligent follow-up questions and mentor guidance"""
    
    def __init__(self):
        self.openai_client = openai
        
    async def analyze_job_for_follow_ups(self, job_id: str, job_data: Dict[str, Any]):
        """Analyze job and generate intelligent follow-up questions"""
        try:
            # Generate smart questions based on job content
            questions = await self._generate_mentor_questions(job_data)
            
            # Store high-priority questions
            for question in questions:
                await db_manager.create_follow_up_question(
                    job_id=job_id,
                    question=question['question'],
                    context=question['context'],
                    priority=question['priority']
                )
                
        except Exception as e:
            logger.error(f"Error analyzing job for follow-ups: {e}")

    async def _generate_mentor_questions(self, job_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate mentor-style questions using AI"""
        
        prompt = f"""
        You are a world-class job application mentor. Based on this job posting, generate 2-3 smart follow-up questions that would help the job seeker apply successfully. Focus on actionable insights.

        Job: {job_data.get('title', '')} at {job_data.get('company', '')}
        Location: {job_data.get('location', '')}
        Description: {job_data.get('full_description', '')[:500]}...

        Generate questions like:
        - Skill gaps or certifications to highlight
        - Company research suggestions  
        - Application timing advice
        - Interview preparation tips

        Return JSON format:
        {{
            "questions": [
                {{
                    "question": "Question text here",
                    "context": {{"job_title": "", "company": "", "reasoning": ""}},
                    "priority": "high|medium|low"
                }}
            ]
        }}
        """

        try:
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=600,
                    temperature=0.7
                )
            )
            
            ai_response = response.choices[0].message.content.strip()
            result = json.loads(ai_response)
            return result.get("questions", [])
            
        except Exception as e:
            logger.error(f"AI question generation failed: {e}")
            return self._fallback_questions(job_data)

    def _fallback_questions(self, job_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Fallback questions when AI fails"""
        title = job_data.get('title', 'this position')
        company = job_data.get('company', 'this company')
        
        return [
            {
                "question": f"Have you researched {company}'s recent projects and company culture to tailor your application?",
                "context": {"job_title": title, "company": company, "type": "research"},
                "priority": "high"
            },
            {
                "question": f"Do you have specific examples that demonstrate the key skills required for this {title} role?",
                "context": {"job_title": title, "company": company, "type": "skills"},
                "priority": "medium"
            },
            {
                "question": f"What questions would you ask in an interview to show genuine interest in {company}?",
                "context": {"job_title": title, "company": company, "type": "interview_prep"},
                "priority": "medium"
            }
        ]

    async def get_personalized_guidance(self, job_id: str) -> Dict[str, Any]:
        """Get personalized guidance for a specific job application"""
        try:
            job_data = await db_manager.get_job(job_id)
            if not job_data:
                return {"error": "Job not found"}

            # Get user's recent application patterns for personalization
            recent_feedback = await self._get_user_patterns()
            
            guidance = await self._generate_personalized_guidance(job_data, recent_feedback)
            return guidance
            
        except Exception as e:
            logger.error(f"Error generating guidance: {e}")
            return {"error": "Failed to generate guidance"}

    async def _get_user_patterns(self) -> Dict[str, Any]:
        """Analyze user patterns from recent feedback"""
        # This would analyze user's swiping patterns, preferences, etc.
        # For now, return basic structure
        return {
            "preferred_job_types": [],
            "common_interests": [],
            "application_frequency": "moderate"
        }

    async def _generate_personalized_guidance(self, job_data: Dict[str, Any], user_patterns: Dict[str, Any]) -> Dict[str, Any]:
        """Generate personalized application guidance"""
        
        guidance = {
            "application_strategy": self._get_application_strategy(job_data),
            "timeline_advice": self._get_timeline_advice(job_data),
            "preparation_checklist": self._get_preparation_checklist(job_data),
            "motivation": self._get_encouraging_message(job_data)
        }
        
        return guidance

    def _get_application_strategy(self, job_data: Dict[str, Any]) -> List[str]:
        """Get application strategy tips"""
        return [
            f"Research {job_data.get('company', 'the company')}'s recent news and achievements",
            "Customize your resume to highlight relevant experience",
            "Prepare specific examples that match their requirements",
            "Apply within 48 hours for better visibility"
        ]

    def _get_timeline_advice(self, job_data: Dict[str, Any]) -> Dict[str, str]:
        """Get timeline recommendations"""
        return {
            "apply_by": "Within 48 hours",
            "follow_up_after": "1 week if no response", 
            "preparation_time": "2-3 hours for quality application",
            "deadline_urgency": "High - apply soon for November timeline"
        }

    def _get_preparation_checklist(self, job_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get preparation checklist"""
        return [
            {"task": "Company research", "time": "30 mins", "priority": "high"},
            {"task": "Resume customization", "time": "45 mins", "priority": "high"},
            {"task": "Cover letter draft", "time": "45 mins", "priority": "medium"},
            {"task": "Interview questions prep", "time": "30 mins", "priority": "medium"}
        ]

    def _get_encouraging_message(self, job_data: Dict[str, Any]) -> str:
        """Get encouraging mentor message"""
        return f"🚀 You've got this! This {job_data.get('title', 'opportunity')} aligns well with your goals. Remember, every application is practice, and November is approaching - let's make each one count!"

class NotificationManager:
    """Manages notifications and reminders"""
    
    async def process_pending_notifications(self):
        """Process any pending notifications"""
        try:
            # Get jobs that need follow-up
            pending_apps = await self._get_pending_applications()
            
            for app in pending_apps:
                await self._send_reminder_notification(app)
                
        except Exception as e:
            logger.error(f"Error processing notifications: {e}")

    async def _get_pending_applications(self) -> List[Dict[str, Any]]:
        """Get applications that need follow-up"""
        # This would query for applications with deadlines approaching, etc.
        return []

    async def _send_reminder_notification(self, app_data: Dict[str, Any]):
        """Send reminder notification"""
        # This would integrate with email/SMS/push notifications
        logger.info(f"Reminder: Follow up on application for {app_data.get('title', 'job')}")

# Global instances
follow_up_manager = FollowUpManager()
notification_manager = NotificationManager()
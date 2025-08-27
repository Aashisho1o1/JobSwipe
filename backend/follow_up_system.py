"""
Intelligent Follow-up System
Acts as your personal job application mentor with smart questions and guidance
"""

import asyncio
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from openai import OpenAI
import logging

logger = logging.getLogger(__name__)

class FollowUpManager:
    """Manages intelligent follow-up questions and mentor guidance"""
    
    def __init__(self, db_manager, openai_client: Optional[OpenAI]):
        self.db_manager = db_manager
        self.openai_client = openai_client
        
    async def analyze_job_for_follow_ups(self, job_id: str, job_data: Dict[str, Any]):
        """Analyze job and generate intelligent follow-up questions"""
        try:
            # Generate smart questions based on job content
            questions = await self._generate_mentor_questions(job_data)
            
            # Store high-priority questions
            for question in questions:
                await self.db_manager.create_follow_up_question(
                    job_id=job_id,
                    question=question['question'],
                    context=question['context'],
                    priority=question['priority']
                )
                
        except Exception as e:
            logger.error(f"Error analyzing job for follow-ups: {e}")

    async def _generate_mentor_questions(self, job_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate mentor-style questions using AI with user preference context"""
        
        # Get user preferences for personalization
        user_prefs = await self.db_manager.get_user_preferences()
        pref_context = ""
        if user_prefs:
            pref_types = [p['preference_type'] for p in user_prefs[:3]]
            pref_context = f"User shows interest in: {', '.join(pref_types)}. "
        
        prompt = f"""
        You are a world-class job application mentor helping a recent graduate targeting November 2024 job start dates. 
        {pref_context}Based on this job posting, generate 3-4 smart follow-up questions that would help them apply successfully.

        Job: {job_data.get('title', '')} at {job_data.get('company', '')}
        Location: {job_data.get('location', '')}
        Description: {job_data.get('full_description', '')[:800]}...
        Required Skills: {job_data.get('qualifications', [])}

        Generate actionable mentor questions focusing on:
        - Skill demonstration and gap bridging
        - Company culture research and alignment  
        - Application differentiation strategies
        - Interview preparation with specifics
        - Timeline optimization for November start

        Return valid JSON format:
        {{
            "questions": [
                {{
                    "question": "Specific actionable question here",
                    "category": "research|skills|application|interview|timeline",
                    "context": {{"job_title": "{job_data.get('title', '')}", "company": "{job_data.get('company', '')}", "reasoning": "why this question matters"}},
                    "priority": "high|medium|low"
                }}
            ]
        }}
        """

        try:
            # Use modern OpenAI client
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=800,
                    temperature=0.7
                )
            )
            
            ai_response = response.choices[0].message.content.strip()
            
            # Clean JSON response
            if ai_response.startswith('```json'):
                ai_response = ai_response.replace('```json', '').replace('```', '')
            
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
                "category": "research",
                "context": {"job_title": title, "company": company, "reasoning": "Company research shows genuine interest"},
                "priority": "high"
            },
            {
                "question": f"Do you have specific examples that demonstrate the key skills required for this {title} role?",
                "category": "skills",
                "context": {"job_title": title, "company": company, "reasoning": "Concrete examples differentiate applications"},
                "priority": "medium"
            },
            {
                "question": f"What questions would you ask in an interview to show genuine interest in {company}?",
                "category": "interview",
                "context": {"job_title": title, "company": company, "reasoning": "Thoughtful questions demonstrate preparation"},
                "priority": "medium"
            },
            {
                "question": f"Given the November timeline, when is the optimal time to apply for this {title} position?",
                "category": "timeline",
                "context": {"job_title": title, "company": company, "reasoning": "Strategic timing improves application visibility"},
                "priority": "high"
            }
        ]

    async def analyze_and_learn_from_interaction(self, job_id: str, action: str, metadata: Dict[str, Any] = None):
        """Analyze user interaction and extract ML features for preference learning"""
        try:
            job_data = await self.db_manager.get_job(job_id)
            if not job_data:
                return

            # Extract features from the job
            features = await self._extract_ml_features(job_data)
            
            # Store features in database
            await self.db_manager.store_ml_features(job_id, features)
            
            # Update user preferences based on interaction
            await self._update_preferences_from_action(job_data, action, features, metadata)
            
            # Record the interaction
            await self.db_manager.record_user_feedback(job_id, action, metadata or {})
            
        except Exception as e:
            logger.error(f"Error in interaction analysis: {e}")

    async def _extract_ml_features(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract ML features from job data"""
        features = {}
        
        # Basic text features
        title = job_data.get('title', '').lower()
        company = job_data.get('company', '').lower()
        location = job_data.get('location', '').lower()
        description = job_data.get('full_description', '').lower()
        
        # Job level features
        if any(level in title for level in ['senior', 'lead', 'principal', 'manager']):
            features['seniority_level'] = {'value': 3, 'text': 'senior', 'method': 'keyword_analysis'}
        elif any(level in title for level in ['junior', 'entry', 'graduate', 'intern']):
            features['seniority_level'] = {'value': 1, 'text': 'entry', 'method': 'keyword_analysis'}
        else:
            features['seniority_level'] = {'value': 2, 'text': 'mid', 'method': 'keyword_analysis'}
        
        # Industry classification
        industries = {
            'tech': ['software', 'technology', 'startup', 'ai', 'machine learning', 'data'],
            'finance': ['bank', 'financial', 'trading', 'investment', 'fintech'],
            'healthcare': ['health', 'medical', 'hospital', 'pharmaceutical', 'biotech'],
            'consulting': ['consulting', 'advisory', 'strategy', 'management']
        }
        
        for industry, keywords in industries.items():
            if any(keyword in company or keyword in description for keyword in keywords):
                features['industry'] = {'value': None, 'text': industry, 'method': 'keyword_analysis'}
                break
        
        # Remote/hybrid classification
        if any(remote in description for remote in ['remote', 'work from home', 'distributed']):
            features['work_arrangement'] = {'value': 1, 'text': 'remote', 'method': 'keyword_analysis'}
        elif any(hybrid in description for hybrid in ['hybrid', 'flexible']):
            features['work_arrangement'] = {'value': 0.5, 'text': 'hybrid', 'method': 'keyword_analysis'}
        else:
            features['work_arrangement'] = {'value': 0, 'text': 'onsite', 'method': 'keyword_analysis'}
        
        # Technical skills extraction
        tech_skills = ['python', 'javascript', 'react', 'sql', 'aws', 'docker', 'kubernetes', 
                      'machine learning', 'data science', 'api', 'microservices']
        
        found_skills = [skill for skill in tech_skills if skill in description]
        if found_skills:
            features['technical_skills'] = {
                'value': len(found_skills), 
                'text': ', '.join(found_skills[:5]), 
                'method': 'keyword_extraction'
            }
        
        # Location desirability (can be enhanced with user location preferences)
        major_cities = ['new york', 'san francisco', 'seattle', 'austin', 'chicago', 'boston']
        if any(city in location for city in major_cities):
            features['location_tier'] = {'value': 3, 'text': 'major_city', 'method': 'geo_analysis'}
        
        return features

    async def _update_preferences_from_action(self, job_data: Dict[str, Any], action: str, 
                                           features: Dict[str, Any], metadata: Dict[str, Any] = None):
        """Update user preferences based on their action"""
        
        # Weight actions differently
        action_weights = {
            'swipe_right': 0.8,
            'apply': 1.0,
            'swipe_left': -0.5,
            'dismiss': -0.3
        }
        
        weight = action_weights.get(action, 0.1)
        confidence = min(abs(weight), 0.9)
        
        # Update preferences based on extracted features
        for feature_name, feature_data in features.items():
            if isinstance(feature_data, dict) and feature_data.get('text'):
                await self.db_manager.update_user_preference(
                    preference_type=feature_name,
                    preference_value=feature_data['text'],
                    weight=weight,
                    confidence=confidence,
                    source=f'interaction_{action}'
                )
        
        # Update company preference
        if job_data.get('company'):
            await self.db_manager.update_user_preference(
                preference_type='company',
                preference_value=job_data['company'],
                weight=weight * 0.7,  # Companies less stable preference
                confidence=confidence * 0.8,
                source=f'interaction_{action}'
            )
        
        # Update location preference
        if job_data.get('location'):
            await self.db_manager.update_user_preference(
                preference_type='location',
                preference_value=job_data['location'],
                weight=weight * 0.6,
                confidence=confidence * 0.7,
                source=f'interaction_{action}'
            )

    async def get_personalized_guidance(self, job_id: str) -> Dict[str, Any]:
        """Get personalized guidance for a specific job application"""
        try:
            job_data = await self.db_manager.get_job(job_id)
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

# Instances should be created with proper dependency injection in main.py